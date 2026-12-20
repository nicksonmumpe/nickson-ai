# Terminal Research Agent

A Python CLI that searches the web, extracts source text, and produces a cited research report with OpenAI.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
Copy-Item .env.example .env
```

Add `OPENAI_API_KEY` to `.env`, then load it in PowerShell:

```powershell
$env:OPENAI_API_KEY = (Get-Content .env | Select-String '^OPENAI_API_KEY=').ToString().Split('=', 2)[1]
```

## Run

```powershell
research-agent "latest developments in solid-state batteries"
```

## Web app

Start the API locally:

```powershell
uvicorn research_agent:app --host 0.0.0.0 --port 8000 --reload
```

Open `docs/index.html` through VS Code Live Preview or a local static server. Set the API URL in `docs/config.js`.

## GitHub Pages

This repository can host the frontend with GitHub Pages. The Python API requires a server-side host such as Render or Railway because GitHub Pages is static and cannot safely store `OPENAI_API_KEY`.

1. Deploy the FastAPI app to Render or Railway.
2. Set `OPENAI_API_KEY` and `ALLOWED_ORIGINS=https://<github-user>.github.io` on the backend.
3. Set `window.RESEARCH_API_URL` in `docs/config.js` to the backend URL.
4. Enable Pages in GitHub repository settings and select the `main` branch, `/docs` folder.

You can also adjust source count and model:

```powershell
research-agent "AI regulation in 2026" --results 8 --model gpt-4o-mini
```
