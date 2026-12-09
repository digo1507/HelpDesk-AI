const $ = (selector) => document.querySelector(selector);
const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (char) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
}[char]));

async function loadCatalog() {
  const response = await fetch("/api/catalog");
  const catalog = await response.json();
  if (!response.ok) throw new Error(catalog.error || `Error HTTP ${response.status}`);
  $("#incident").innerHTML += catalog.incidents.map((item) =>
    `<option value="${escapeHtml(item.id)}">${escapeHtml(item.id)} · ${escapeHtml(item.title)}</option>`).join("");
  $("#symptom-options").innerHTML = catalog.symptoms.map((value) => `<option value="${escapeHtml(value)}">`).join("");
}

async function runDiagnosis() {
  const status = $("#status");
  status.textContent = "";
  const incidentId = $("#incident").value;
  const symptom = $("#symptom").value.trim();
  if (!incidentId && !symptom) {
    status.textContent = "Selecciona una incidencia o escribe un síntoma.";
    return;
  }
  const button = $("#diagnose-button");
  button.disabled = true;
  try {
    const response = await fetch("/api/diagnose", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(incidentId ? { incident_id: incidentId } : { symptom })
    });
    const diagnosis = await response.json();
    if (!response.ok) throw new Error(diagnosis.error || `Error HTTP ${response.status}`);
    $("#diagnosis").hidden = false;
    $("#diagnosis").innerHTML = `<div class="result-card"><h3>${escapeHtml(diagnosis.incident.title)}</h3>` +
      `<p><strong>Componente:</strong> ${escapeHtml(diagnosis.component)}</p>` +
      `<p><strong>Síntomas:</strong> ${diagnosis.symptoms.map(escapeHtml).join(", ")}</p>` +
      `<p><strong>Causa más probable:</strong> ${escapeHtml(diagnosis.cause)}</p>` +
      `<p><strong>Solución recomendada:</strong> ${escapeHtml(diagnosis.solution)}</p></div>`;
  } catch (error) {
    status.textContent = error.message;
  } finally {
    button.disabled = false;
  }
}

$("#diagnose-button").addEventListener("click", runDiagnosis);
loadCatalog().catch((error) => { $("#status").textContent = error.message; });
