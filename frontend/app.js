"use strict";

const API_URL = "http://127.0.0.1:5000/api/tasks";
const STATUSES = [
  { value: "pending", label: "Pending" },
  { value: "in_progress", label: "In progress" },
  { value: "completed", label: "Completed" },
];

const taskList = document.querySelector("#task-list");
const taskForm = document.querySelector("#task-form");
const submitButton = document.querySelector("#submit-button");
const refreshButton = document.querySelector("#refresh-button");
const notice = document.querySelector("#notice");
let noticeTimer;

document.querySelector("#today-label").textContent = new Intl.DateTimeFormat(undefined, {
  weekday: "short",
  month: "short",
  day: "numeric",
}).format(new Date());

function showNotice(message, type) {
  window.clearTimeout(noticeTimer);
  notice.textContent = message;
  notice.className = `notice ${type}`;
  notice.hidden = false;
  noticeTimer = window.setTimeout(() => { notice.hidden = true; }, 4500);
}

async function request(path = "", options = {}) {
  let response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...options,
      headers: { "Content-Type": "application/json", ...options.headers },
    });
  } catch {
    throw new Error("Could not connect to the API. Check that the backend is running.");
  }

  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(body.error || `The request failed (${response.status}).`);
  }
  return body;
}

function makeStatusSelect(task) {
  const select = document.createElement("select");
  select.className = "status-select";
  select.setAttribute("aria-label", `Status for ${task.title}`);
  STATUSES.forEach(({ value, label }) => {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = label;
    option.selected = task.status === value;
    select.append(option);
  });
  select.addEventListener("change", async () => {
    select.disabled = true;
    try {
      await request(`/${task.id}`, {
        method: "PUT",
        body: JSON.stringify({ status: select.value }),
      });
      showNotice("Task status updated.", "success");
      await loadTasks();
    } catch (error) {
      showNotice(error.message, "error");
      select.disabled = false;
      select.value = task.status;
    }
  });
  return select;
}

function makeTaskCard(task) {
  const card = document.createElement("article");
  card.className = "task-card";

  const topline = document.createElement("div");
  topline.className = "task-topline";
  const title = document.createElement("h3");
  title.className = "task-title";
  title.textContent = task.title;
  const remove = document.createElement("button");
  remove.className = "delete-button";
  remove.type = "button";
  remove.textContent = "Delete";
  remove.setAttribute("aria-label", `Delete ${task.title}`);
  remove.addEventListener("click", async () => {
    remove.disabled = true;
    try {
      await request(`/${task.id}`, { method: "DELETE" });
      showNotice("Task deleted.", "success");
      await loadTasks();
    } catch (error) {
      showNotice(error.message, "error");
      remove.disabled = false;
    }
  });
  topline.append(title, remove);
  card.append(topline);

  if (task.description) {
    const description = document.createElement("p");
    description.className = "task-description";
    description.textContent = task.description;
    card.append(description);
  }

  const meta = document.createElement("div");
  meta.className = "task-meta";
  const date = document.createElement("span");
  date.className = "task-date";
  date.textContent = `Created ${new Intl.DateTimeFormat(undefined, {
    month: "short", day: "numeric", year: "numeric",
  }).format(new Date(`${task.created_at}Z`))}`;
  meta.append(date, makeStatusSelect(task));
  card.append(meta);
  return card;
}

function updateSummary(tasks) {
  document.querySelector("#total-count").textContent = String(tasks.length);
  document.querySelector("#progress-count").textContent =
    String(tasks.filter((task) => task.status === "in_progress").length);
  document.querySelector("#completed-count").textContent =
    String(tasks.filter((task) => task.status === "completed").length);
}

async function loadTasks() {
  taskList.replaceChildren();
  const loading = document.createElement("div");
  loading.className = "state-message";
  loading.textContent = "Loading your tasks…";
  taskList.append(loading);
  refreshButton.disabled = true;
  try {
    const { tasks } = await request();
    updateSummary(tasks);
    taskList.replaceChildren();
    if (tasks.length === 0) {
      const empty = document.createElement("div");
      empty.className = "state-message";
      empty.textContent = "No tasks yet. Add your first task to get started.";
      taskList.append(empty);
      return;
    }
    tasks.forEach((task) => taskList.append(makeTaskCard(task)));
  } catch (error) {
    updateSummary([]);
    taskList.replaceChildren();
    const failed = document.createElement("div");
    failed.className = "state-message error";
    failed.textContent = error.message;
    taskList.append(failed);
  } finally {
    refreshButton.disabled = false;
  }
}

taskForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(taskForm);
  const task = {
    title: formData.get("title").trim(),
    description: formData.get("description").trim(),
    status: formData.get("status"),
  };
  if (!task.title) {
    showNotice("Please enter a task title.", "error");
    return;
  }

  submitButton.disabled = true;
  submitButton.textContent = "Creating…";
  try {
    await request("", { method: "POST", body: JSON.stringify(task) });
    taskForm.reset();
    showNotice("Task created successfully.", "success");
    await loadTasks();
  } catch (error) {
    showNotice(error.message, "error");
  } finally {
    submitButton.disabled = false;
    submitButton.innerHTML = 'Create task <span aria-hidden="true">→</span>';
  }
});

refreshButton.addEventListener("click", loadTasks);
loadTasks();
