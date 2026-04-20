let retryCount = 0;
let completedSteps = 0;
let totalSteps = 0;
let currentSource = null;

function setText(id, text) {
  document.getElementById(id).textContent = text;
}

function clearElement(id) {
  document.getElementById(id).innerHTML = "";
}

function appendTrace(message) {
  const box = document.getElementById("traceOutput");
  box.textContent += message + "\n";
  box.scrollTop = box.scrollHeight;
}

function addEvent(text, cls = "") {
  const timeline = document.getElementById("timeline");
  const el = document.createElement("div");
  el.className = `event ${cls}`;
  el.textContent = text;
  timeline.appendChild(el);
  timeline.scrollTop = timeline.scrollHeight;
}

function updateSummary(status) {
  setText("wfStatus", `Status: ${status}`);
  setText("wfSteps", `Steps: ${completedSteps}/${totalSteps}`);
  setText("wfRetries", `Retries: ${retryCount}`);
}

function safeParse(data) {
  try {
    return JSON.parse(data);
  } catch {
    return data;
  }
}

function renderPlan(steps) {
  const planList = document.getElementById("planList");
  planList.innerHTML = "";

  steps.forEach((step, index) => {
    const item = document.createElement("div");
    item.className = "plan-item";
    item.textContent = `${index + 1}. ${step.description || step.step_name || step.name || "Unnamed step"}`;
    planList.appendChild(item);
  });
}

function loadSampleTask() {
  document.getElementById("task").value =
    "Research three flood segmentation methods and write a final summary for a student audience.";
}

function formatFinalOutput(text) {
  return text || "";
}

async function submitTask() {
  if (currentSource) {
    currentSource.close();
    currentSource = null;
  }

  retryCount = 0;
  completedSteps = 0;
  totalSteps = 0;

  clearElement("timeline");
  clearElement("planList");
  setText("draftOutput", "");
  setText("finalOutput", "");
  setText("traceOutput", "");
  updateSummary("starting");

  const task = document.getElementById("task").value.trim();
  if (!task) {
    addEvent("Please enter a task before running the workflow.", "failed");
    updateSummary("invalid-input");
    return;
  }

  try {
    const response = await fetch("http://localhost:8000/api/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ task })
    });

    if (!response.ok) {
      const text = await response.text();
      throw new Error(`Task creation failed: ${text}`);
    }

    const data = await response.json();
    const workflowId = data.workflow_id;

    setText("wfId", `Workflow: ${workflowId}`);
    addEvent(`Workflow accepted: ${workflowId}`, "running");
    appendTrace(`create_task: ${JSON.stringify(data, null, 2)}`);
    updateSummary("running");

    const eventSource = new EventSource(`http://localhost:8000/api/stream/${workflowId}`);
    currentSource = eventSource;

    eventSource.addEventListener("plan_created", (event) => {
      const parsed = safeParse(event.data);
      const steps = parsed.steps || [];
      totalSteps = steps.length || 0;
      renderPlan(steps);
      addEvent(`Plan created with ${steps.length} step(s).`, "queued");
      appendTrace(`plan_created: ${JSON.stringify(parsed, null, 2)}`);
      updateSummary("running");
    });

    eventSource.addEventListener("step_queued", (event) => {
      const parsed = safeParse(event.data);
      addEvent(`${capitalize(parsed.agent)} queued.`, "queued");
      appendTrace(`step_queued: ${JSON.stringify(parsed, null, 2)}`);
    });

    eventSource.addEventListener("step_started", (event) => {
      const parsed = safeParse(event.data);
      addEvent(`${capitalize(parsed.agent)} started.`, "running");
      appendTrace(`step_started: ${JSON.stringify(parsed, null, 2)}`);
    });

    eventSource.addEventListener("step_retrying", (event) => {
      const parsed = safeParse(event.data);
      retryCount += 1;
      addEvent(`${capitalize(parsed.agent)} retrying (attempt ${parsed.retry_count}).`, "queued");
      appendTrace(`step_retrying: ${JSON.stringify(parsed, null, 2)}`);
      updateSummary("retrying");
    });

    eventSource.addEventListener("step_completed", (event) => {
      const parsed = safeParse(event.data);
      completedSteps += 1;
      addEvent(`${capitalize(parsed.agent)} completed.`, "done");
      appendTrace(`step_completed: ${JSON.stringify(parsed, null, 2)}`);
      updateSummary("running");
    });

    eventSource.addEventListener("step_failed", (event) => {
      const parsed = safeParse(event.data);
      addEvent(`${capitalize(parsed.agent)} failed: ${parsed.error}`, "failed");
      appendTrace(`step_failed: ${JSON.stringify(parsed, null, 2)}`);
      updateSummary("failed");
    });

    eventSource.addEventListener("partial_text", (event) => {
      const parsed = safeParse(event.data);
      setText("draftOutput", parsed.text || "");
      appendTrace(`partial_text: ${JSON.stringify(parsed, null, 2)}`);
    });

    eventSource.addEventListener("workflow_done", (event) => {
      const parsed = safeParse(event.data);
      setText("finalOutput", formatFinalOutput(parsed.final_output || ""));
      addEvent("Workflow completed successfully.", "done");
      appendTrace(`workflow_done: ${JSON.stringify(parsed, null, 2)}`);
      updateSummary("completed");
      eventSource.close();
      currentSource = null;
    });

    eventSource.onerror = () => {
      addEvent("SSE connection closed or encountered an error.", "failed");
      updateSummary("connection-error");
      appendTrace("eventsource_error");
      eventSource.close();
      currentSource = null;
    };
  } catch (error) {
    addEvent(`Request failed: ${error.message}`, "failed");
    updateSummary("request-failed");
    appendTrace(`request_error: ${error.message}`);
  }
}

function capitalize(value) {
  if (!value || typeof value !== "string") return "Step";
  return value.charAt(0).toUpperCase() + value.slice(1);
}