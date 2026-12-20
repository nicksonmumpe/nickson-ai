import argparse
import os
import sys
from dataclasses import dataclass

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
from openai import OpenAI


@dataclass
class Source:
    title: str
    url: str
    text: str


def search_web(query: str, max_results: int = 6) -> list[dict]:
    with DDGS() as search:
        return list(search.text(query, max_results=max_results))


def fetch_source(url: str, limit: int = 7000) -> str:
    response = requests.get(
        url,
        headers={"User-Agent": "Mozilla/5.0 ResearchAgent/1.0"},
        timeout=15,
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
        element.decompose()

    text = " ".join(soup.stripped_strings)
    return text[:limit]


def collect_sources(query: str, max_results: int) -> list[Source]:
    sources: list[Source] = []
    for result in search_web(query, max_results):
        url = result.get("href") or result.get("url")
        title = result.get("title") or url
        if not url:
            continue

        try:
            text = fetch_source(url)
            if text:
                sources.append(Source(title=title, url=url, text=text))
        except Exception as error:
            print(f"Skipping {url}: {error}", file=sys.stderr)

    return sources


def research(query: str, max_results: int, model: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Set OPENAI_API_KEY before running the agent.")

    sources = collect_sources(query, max_results)
    if not sources:
        return "No usable web sources were found."

    evidence = "\n\n".join(
        f"SOURCE {index}\nTitle: {source.title}\nURL: {source.url}\nContent:\n{source.text}"
        for index, source in enumerate(sources, start=1)
    )

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=model,
        instructions=(
            "You are a research analyst. Answer only from the supplied evidence. "
            "State uncertainty clearly, distinguish facts from inference, and cite "
            "sources inline as [Source N]. End with a 'Sources' list containing the "
            "number, title, and URL. Do not invent sources or unsupported claims."
        ),
        input=f"Research question: {query}\n\nEvidence:\n{evidence}",
    )

    return response.output_text


def main() -> None:
    parser = argparse.ArgumentParser(description="Terminal AI research agent")
    parser.add_argument("query", nargs="+", help="Research question")
    parser.add_argument("--results", type=int, default=6, help="Maximum sources")
    parser.add_argument("--model", default="gpt-4o-mini", help="OpenAI model")
    args = parser.parse_args()

    query = " ".join(args.query)
    print("\nSearching the web...\n")

    try:
        report = research(query, args.results, args.model)
    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1)

    print(report)


class ResearchRequest(BaseModel):
    query: str
    results: int = 6
    model: str = "gpt-4o-mini"


app = FastAPI(title="Research Agent API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "*").split(","),
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/research")
def api_research(request: ResearchRequest) -> dict:
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="A research question is required.")
    if not 1 <= request.results <= 10:
        raise HTTPException(status_code=400, detail="results must be between 1 and 10.")

    try:
        report = research(request.query, request.results, request.model)
    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=502, detail=f"Research failed: {error}") from error

    return {"query": request.query, "report": report}


if __name__ == "__main__":
    main()
