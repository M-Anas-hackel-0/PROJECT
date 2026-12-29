(() => {
  const authView = document.querySelector("#auth-view");
  const dashboardView = document.querySelector("#dashboard-view");
  const csrfToken = document.querySelector('meta[name="csrf-token"]').content;
  const filters = { due: "" };
  let editingTaskId = null;
  let tasks = [];
  let searchTimer;

  async function api(url, options = {}) {
    const headers = new Headers(options.headers || {});
    if (options.body) headers.set("Content-Type", "application/json");
    if (options.method && options.method !== "GET") headers.set("X-CSRFToken", csrfToken);
    const response = await fetch(url, { ...options, headers, credentials: "same-origin" });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || "Something went wrong. Please try again.");
    return data;
  }

  function showAuth(tab = "login") {
    authView.hidden = false;
    dashboardView.hidden = true;
    document.querySelector("#account-area").hidden = true;
    selectAuthTab(tab);
  }

  function selectAuthTab(tab) {
    document.querySelectorAll("[data-auth-tab]").forEach((button) => {
      button.classList.toggle("active", button.dataset.authTab === tab);
    });
    document.querySelector("#login-form").hidden = tab !== "login";
    document.querySelector("#register-form").hidden = tab !== "register";
  }

  function showError(form, message) {
    form.querySelector(".form-error").textContent = message;
  }

  function formValues(form) {
    return Object.fromEntries(new FormData(form).entries());
  }

  async function initialize() {
    try {
      const session = await api("/api/session");
      if (!session.authenticated) return showAuth();
      authView.hidden = true;
      dashboardView.hidden = false;
      document.querySelector("#account-area").hidden = false;
      document.querySelector("#welcome-user").textContent = `Hello, ${session.username}`;
      await refreshDashboard();
    } catch (error) {
      showAuth();
      showError(document.querySelector("#login-form"), error.message);
    }
  }

  document.querySelectorAll("[data-auth-tab]").forEach((button) => {
    button.addEventListener("click", () => selectAuthTab(button.dataset.authTab));
  });

  for (const [formId, endpoint] of [
    ["login-form", "/api/auth/login"],
    ["register-form", "/api/auth/register"],
  ]) {
    const form = document.getElementById(formId);
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      showError(form, "");
      try {
        await api(endpoint, { method: "POST", body: JSON.stringify(formValues(form)) });
        window.location.reload();
      } catch (error) {
        showError(form, error.message);
      }
    });
  }

  document.querySelector("#logout-button").addEventListener("click", async () => {
    try {
      await api("/api/auth/logout", { method: "POST" });
      window.location.reload();
    } catch (error) {
      showAlert(error.message);
    }
  });

  function showAlert(message) {
    const alert = document.querySelector("#alert-strip");
    alert.textContent = message;
    alert.hidden = false;
  }

  async function refreshDashboard() {
    const params = new URLSearchParams();
    for (const key of ["category", "status", "priority", "q"]) {
      const inputId = key === "q" ? "search-input" : `${key}-filter`;
      const value = document.getElementById(inputId)?.value || "";
      if (value) params.set(key, value);
    }
    if (filters.due) params.set("due", filters.due);
    const [taskResult, summary] = await Promise.all([
      api(`/api/tasks?${params}`),
      api("/api/summary"),
    ]);
    tasks = taskResult.tasks;
    renderSummary(summary);
    renderTasks(tasks);
  }

  function renderSummary(summary) {
    document.querySelector("#total-count").textContent = summary.total;
    document.querySelector("#overdue-count").textContent = summary.overdue;
    document.querySelector("#upcoming-count").textContent = summary.upcoming;
    document.querySelector("#workload-hours").textContent = summary.workload_hours;
    const completed = summary.counts.Completed || 0;
    const percentage = summary.total ? Math.round((completed / summary.total) * 100) : 0;
    document.querySelector("#progress-fill").style.width = `${percentage}%`;
    document.querySelector("#progress-caption").textContent = summary.total
      ? `${completed} of ${summary.total} tasks complete · ${percentage}%`
      : "No tasks yet — your first one is a good start.";
    const rows = [
      ["Pending", "pending"],
      ["In Progress", "progress"],
      ["Completed", "complete"],
    ];
    const breakdown = document.querySelector("#status-breakdown");
    breakdown.replaceChildren(...rows.map(([label, css]) => {
      const row = document.createElement("div");
      row.className = "status-line";
      const name = document.createElement("span");
      const dot = document.createElement("i");
      dot.className = `status-dot ${css}`;
      name.append(dot, document.createTextNode(label));
      const count = document.createElement("strong");
      count.textContent = summary.counts[label] || 0;
      row.append(name, count);
      return row;
    }));
    const alert = document.querySelector("#alert-strip");
    if (summary.overdue) {
      alert.textContent = `You have ${summary.overdue} overdue task${summary.overdue === 1 ? "" : "s"}. Take a look and decide what to do next.`;
      alert.hidden = false;
    } else {
      alert.hidden = true;
    }
  }

  function appendEmptyState(parent, filtered) {
    const state = document.createElement("div");
    state.className = "empty-state";
    const icon = document.createElement("div");
    icon.className = "empty-icon";
    icon.textContent = "✳";
    const heading = document.createElement("h3");
    heading.textContent = filtered ? "No matching tasks" : "A fresh start";
    const message = document.createElement("p");
    message.textContent = filtered
      ? "Try adjusting your filters or search."
      : "Add your first task and make a plan that feels good.";
    state.append(icon, heading, message);
    parent.append(state);
  }

  function renderTasks(list) {
    const container = document.querySelector("#task-list");
    container.replaceChildren();
    if (!list.length) {
      const filtered = Boolean(filters.due || document.querySelector("#search-input").value
        || document.querySelector("#category-filter").value
        || document.querySelector("#status-filter").value
        || document.querySelector("#priority-filter").value);
      return appendEmptyState(container, filtered);
    }
    list.forEach((task) => container.append(renderTask(task)));
  }

  function renderTask(task) {
    const card = document.createElement("article");
    card.className = `task-card${task.status === "Completed" ? " completed" : ""}`;
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.className = "task-check";
    checkbox.checked = task.status === "Completed";
    checkbox.setAttribute("aria-label", `Mark ${task.title} complete`);
    checkbox.addEventListener("change", () => updateTask(task.id, {
      status: checkbox.checked ? "Completed" : "Pending",
    }));

    const main = document.createElement("div");
    main.className = "task-main";
    const titleRow = document.createElement("div");
    titleRow.className = "task-title-row";
    const title = document.createElement("span");
    title.className = "task-title";
    title.textContent = task.title;
    const priority = document.createElement("span");
    priority.className = `task-badge priority-${task.priority.toLowerCase()}`;
    priority.textContent = task.priority;
    const status = document.createElement("span");
    status.className = "task-badge status-badge";
    status.textContent = task.status;
    titleRow.append(title, priority, status);
    main.append(titleRow);

    if (task.description) {
      const description = document.createElement("p");
      description.className = "task-description";
      description.textContent = task.description;
      main.append(description);
    }
    const metadata = document.createElement("div");
    metadata.className = "task-meta";
    const dateLabel = formatDueDate(task.due_date, task.status);
    const due = document.createElement("span");
    due.textContent = dateLabel.text;
    if (dateLabel.overdue) due.className = "overdue-text";
    const category = document.createElement("span");
    category.textContent = task.category;
    const hours = document.createElement("span");
    hours.textContent = `${task.estimated_hours}h`;
    metadata.append(due, category, hours);
    main.append(metadata);

    const reason = document.createElement("div");
    reason.className = "recommendation";
    const strong = document.createElement("strong");
    strong.textContent = `Suggested ${task.recommendation.priority} · ${task.recommendation.score}/100`;
    const explanation = document.createElement("span");
    explanation.textContent = ` — ${task.recommendation.reasons.join(" · ")}`;
    reason.append(strong, explanation);
    main.append(reason);

    const actions = document.createElement("div");
    actions.className = "task-actions";
    const edit = document.createElement("button");
    edit.className = "task-action";
    edit.type = "button";
    edit.textContent = "Edit";
    edit.addEventListener("click", () => openTaskDialog(task));
    const remove = document.createElement("button");
    remove.className = "task-action delete";
    remove.type = "button";
    remove.textContent = "Delete";
    remove.addEventListener("click", () => deleteTask(task.id, task.title));
    actions.append(edit, remove);
    card.append(checkbox, main, actions);
    return card;
  }

  function formatDueDate(value, status) {
    if (!value) return { text: "No deadline", overdue: false };
    const date = new Date(`${value}T00:00:00`);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const overdue = date < today && status !== "Completed";
    return {
      text: `${overdue ? "Overdue · " : "Due "}${date.toLocaleDateString(undefined, { month: "short", day: "numeric" })}`,
      overdue,
    };
  }

  for (const id of ["category-filter", "status-filter", "priority-filter"]) {
    document.getElementById(id).addEventListener("change", () => {
      refreshDashboard().catch((error) => showAlert(error.message));
    });
  }
  document.querySelector("#search-input").addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => refreshDashboard().catch((error) => showAlert(error.message)), 200);
  });
  document.querySelectorAll("[data-due-filter]").forEach((button) => {
    button.addEventListener("click", () => {
      filters.due = button.dataset.dueFilter;
      document.querySelectorAll("[data-due-filter]").forEach((item) => item.classList.toggle("active", item === button));
      refreshDashboard().catch((error) => showAlert(error.message));
    });
  });

  const dialog = document.querySelector("#task-dialog");
  const taskForm = document.querySelector("#task-form");
  function openTaskDialog(task = null) {
    editingTaskId = task?.id ?? null;
    taskForm.reset();
    taskForm.elements.importance.value = task?.importance ?? "3";
    taskForm.elements.estimated_hours.value = task?.estimated_hours ?? "1";
    taskForm.elements.category.value = task?.category ?? "Assignment";
    taskForm.elements.priority.value = task?.priority ?? "Medium";
    taskForm.elements.status.value = task?.status ?? "Pending";
    taskForm.elements.title.value = task?.title ?? "";
    taskForm.elements.description.value = task?.description ?? "";
    taskForm.elements.due_date.value = task?.due_date ?? "";
    document.querySelector("#dialog-title").textContent = task ? "Edit task" : "Add a task";
    document.querySelector(".dialog-error").textContent = "";
    dialog.showModal();
  }
  document.querySelector("#add-task-button").addEventListener("click", () => openTaskDialog());
  document.querySelector("#close-dialog").addEventListener("click", () => dialog.close());
  document.querySelector("#cancel-dialog").addEventListener("click", () => dialog.close());

  taskForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const values = formValues(taskForm);
    values.importance = Number(values.importance);
    values.estimated_hours = Number(values.estimated_hours);
    try {
      await api(editingTaskId ? `/api/tasks/${editingTaskId}` : "/api/tasks", {
        method: editingTaskId ? "PATCH" : "POST",
        body: JSON.stringify(values),
      });
      dialog.close();
      await refreshDashboard();
    } catch (error) {
      document.querySelector(".dialog-error").textContent = error.message;
    }
  });

  async function updateTask(id, changes) {
    try {
      await api(`/api/tasks/${id}`, { method: "PATCH", body: JSON.stringify(changes) });
      await refreshDashboard();
    } catch (error) {
      showAlert(error.message);
      await refreshDashboard();
    }
  }

  async function deleteTask(id, title) {
    if (!window.confirm(`Delete "${title}"? This cannot be undone.`)) return;
    try {
      await api(`/api/tasks/${id}`, { method: "DELETE" });
      await refreshDashboard();
    } catch (error) {
      showAlert(error.message);
    }
  }

  initialize();
})();
