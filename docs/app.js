const queryInput = document.getElementById("query");
const submitButton = document.getElementById("submit");
const resultsSelect = document.getElementById("results");
const report = document.getElementById("report");
const status = document.getElementById("status");

async function checkHealth() {
  try {
    const response = await fetch(`${window.RESEARCH_API_URL}/health`);
    if (!response.ok) throw new Error("API unavailable");
    status.className = "status";
  } catch {
    status.className = "status error";
    status.innerHTML = "<span></span> API offline";
  }
}

async function runResearch() {
  const query = queryInput.value.trim();
  if (!query) {
    queryInput.focus();
    return;
  }

  submitButton.disabled = true;
  submitButton.textContent = "Working";
  report.innerHTML = '<p class="loading">Searching sources and drafting the report...</p>';

  try {
    const response = await fetch(`${window.RESEARCH_API_URL}/api/research`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query,
        results: Number(resultsSelect.value),
      }),
    });

    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Research failed");

    const content = document.createElement("article");
    content.className = "report-content";
    content.textContent = data.report;
    report.replaceChildren(content);
  } catch (error) {
    report.innerHTML = `<div class="error-box">${escapeHtml(error.message)}</div>`;
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Research";
  }
}

function escapeHtml(value) {
  const element = document.createElement("span");
  element.textContent = value;
  return element.innerHTML;
}

submitButton.addEventListener("click", runResearch);
queryInput.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") runResearch();
});

checkHealth();
