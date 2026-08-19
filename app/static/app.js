const form = document.querySelector("#upload-form");
const input = document.querySelector("#file-input");
const dropZone = document.querySelector("#drop-zone");
const dropTitle = document.querySelector("#drop-title");
const dropHelp = document.querySelector("#drop-help");
const submitButton = document.querySelector("#submit-button");
const statusMessage = document.querySelector("#status-message");
const results = document.querySelector("#results");

function setSelectedFile(file) {
  if (!file) return;
  dropTitle.textContent = file.name;
  dropHelp.textContent = `${(file.size / 1024).toFixed(1)} KB · pronto para análise`;
  submitButton.disabled = false;
  statusMessage.textContent = "";
  statusMessage.classList.remove("error");
}

input.addEventListener("change", () => setSelectedFile(input.files[0]));

["dragenter", "dragover"].forEach((eventName) => {
  dropZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropZone.classList.add("dragging");
  });
});

["dragleave", "drop"].forEach((eventName) => {
  dropZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropZone.classList.remove("dragging");
  });
});

dropZone.addEventListener("drop", (event) => {
  const file = event.dataTransfer.files[0];
  if (!file) return;

  const transfer = new DataTransfer();
  transfer.items.add(file);
  input.files = transfer.files;
  setSelectedFile(file);
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const file = input.files[0];
  if (!file) return;

  const payload = new FormData();
  payload.append("file", file);

  submitButton.disabled = true;
  submitButton.textContent = "Processando...";
  statusMessage.textContent = "Validando e analisando os dados...";
  statusMessage.classList.remove("error");

  try {
    const response = await fetch("/api/v1/analyses", {
      method: "POST",
      body: payload,
    });
    const data = await response.json();

    if (!response.ok) {
      const detail = data.detail || {};
      const messages = [detail.message, ...(detail.details || [])].filter(Boolean);
      throw new Error(messages.join(" ") || "Não foi possível analisar o arquivo.");
    }

    renderAnalysis(data);
    statusMessage.textContent = "Análise concluída com sucesso.";
    results.hidden = false;
    results.scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (error) {
    statusMessage.textContent = error.message;
    statusMessage.classList.add("error");
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Analisar execuções";
  }
});

function renderAnalysis(data) {
  const overview = data.overview;
  document.querySelector("#source-file").textContent = `Fonte: ${data.source_file}`;
  document.querySelector("#total-executions").textContent = overview.total_executions;
  document.querySelector("#success-rate").textContent = `${overview.success_rate.toFixed(1)}%`;
  document.querySelector("#success-breakdown").textContent =
    `${overview.successful_executions} sucesso · ${overview.failed_executions} falha(s)`;
  document.querySelector("#average-duration").textContent =
    `${overview.average_duration_seconds.toFixed(1)}s`;
  document.querySelector("#most-used").textContent = overview.most_used_automation;
  document.querySelector("#analysis-summary").textContent = data.summary;

  const insightsList = document.querySelector("#insights-list");
  insightsList.replaceChildren(
    ...data.insights.map((insight) => {
      const item = document.createElement("li");
      item.textContent = insight;
      return item;
    }),
  );

  const table = document.querySelector("#automation-table");
  table.replaceChildren(
    ...data.automations.map((automation) => {
      const row = document.createElement("tr");
      const cells = [
        automation.automation_name,
        automation.executions,
        `${automation.success_rate.toFixed(1)}%`,
        automation.failures,
        `${automation.average_duration_seconds.toFixed(1)}s`,
      ];

      cells.forEach((value, index) => {
        const cell = document.createElement("td");
        if (index === 2) {
          const pill = document.createElement("span");
          pill.className = "rate-pill";
          pill.textContent = value;
          cell.appendChild(pill);
        } else {
          cell.textContent = value;
        }
        row.appendChild(cell);
      });
      return row;
    }),
  );
}

