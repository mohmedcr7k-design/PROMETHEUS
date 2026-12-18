const form = document.getElementById("taskForm");
const input = document.getElementById("taskInput");
const button = document.getElementById("runButton");
const results = document.getElementById("results");
const statusText = document.getElementById("systemStatus");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const task = input.value.trim();
  if (task.length < 8) return;
  button.disabled = true;
  button.querySelector("span").textContent = "جارٍ تحليل المهمة...";
  statusText.textContent = "الوكلاء قيد العمل";
  results.classList.remove("hidden");
  document.getElementById("summary").textContent = "يتم إعداد خطة المهمة...";
  document.getElementById("agentGrid").innerHTML = "";
  document.getElementById("nextSteps").innerHTML = "";
  try {
    const response = await fetch("/api/plan", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({task})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "حدث خطأ أثناء التحليل");
    renderResult(data);
    statusText.textContent = "اكتمل تحليل المهمة";
  } catch (error) {
    document.getElementById("summary").textContent = error.message;
    statusText.textContent = "تعذّر إكمال التحليل";
  } finally {
    button.disabled = false;
    button.querySelector("span").textContent = "حلّل المهمة";
  }
});

function renderResult(data) {
  document.getElementById("summary").textContent = data.summary || "اكتمل التحليل.";
  document.getElementById("modeTag").textContent = data.mode === "ai" ? "AI CONNECTED" : "OFFLINE DEMO";
  const grid = document.getElementById("agentGrid");
  grid.innerHTML = "";
  (data.agents || []).forEach((agent, index) => {
    const card = document.createElement("article");
    card.className = "agent";
    const idx = String(index + 1).padStart(2, "0");
    const indexEl = document.createElement("div");
    indexEl.className = "agent-index";
    indexEl.textContent = `AGENT / ${idx}`;
    const title = document.createElement("h3"); title.textContent = agent.name || "وكيل";
    const role = document.createElement("div"); role.className = "role"; role.textContent = agent.role || "";
    const state = document.createElement("div"); state.className = "state"; state.textContent = "● " + (agent.status === "completed" ? "اكتمل التحليل" : "بانتظار المراجعة");
    const p = document.createElement("p"); p.textContent = agent.result || "";
    card.append(indexEl, title, role, state, p); grid.appendChild(card);
  });
  const list = document.getElementById("nextSteps");
  (data.next_steps || []).forEach(step => {
    const li = document.createElement("li"); li.textContent = step; list.appendChild(li);
  });
  document.getElementById("notice").textContent = data.notice || "";
}
