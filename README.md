# Daymark — AI Smart Task Planner

Daymark is a responsive, private task dashboard for students and small project teams. It supports account creation, task workflows, deadline views, search and filters, progress summaries, and an explainable priority recommendation.

## Run locally

Requires Python 3.10 or later.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
python app.py
```

Open <http://127.0.0.1:5000>. To run the tests:

```powershell
python -m pytest
```

## Demo account

Create a local account through the registration form. Use a non-sensitive demonstration email and a password
of at least 12 characters. Do not submit real passwords, `.env` files or personal accounts. A clean database
will start with no tasks.

## Demo workflow

1. Register and log in.
2. Add a task with title, category, priority, importance, effort and optional due date.
3. Review the explainable priority recommendation.
4. Use search, filters or status controls.
5. Edit or complete the task, then log out.

The SQLite database is created at `instance/tasks.sqlite3`. Set `DATABASE_URL` to use another SQLAlchemy database URL. For a deployed HTTPS site, set a persistent, randomly generated `SECRET_KEY` and `COOKIE_SECURE=true`; keep secrets out of source control. The development server is not intended for production deployment.

## Features

- Password-hashed registration, login, and logout; CSRF protection on state-changing requests; HTTP-only, SameSite cookies.
- Each task is assigned to its creating account as its owner. Reads, edits, and deletes are scoped to that owner; collaborative reassignment and team-sharing are not included.
- Create, edit, complete, and delete tasks, with title, description, category, manual priority, importance, optional due date, effort estimate, and status.
- Search titles/descriptions; filter by category, status, priority, overdue, and the next seven days.
- Dashboard counts for completed/pending/in-progress tasks, overdue and upcoming work, remaining estimated hours, and completion progress.
- In-app overdue banner and date indicators. No email, push, or background notifications are sent.
- Duplicate task titles are rejected per account (case-insensitive after trimming).

## Priority recommendation

Recommendations are deterministic, run locally on the server, and do not use a trained model. A 0–100 score combines urgency (40%), importance (30%), estimated effort (20%), and category (10%). Higher effort scores mean more lead time is needed. The deadline factor increases as the due date approaches and is highest when overdue; tasks without a due date receive a low urgency score. Category factors (0–100) are Assignment 90, Coding 85, Exam 100, Meeting 65, Personal 60, and Other 70. Importance is the user-entered 1–5 rating, scaled to 20–100. The final score maps to Critical (85+), High (65–84), Medium (45–64), or Low (below 45). Each task shows the score and the contributing reasons. This is a transparent guide, not an ML prediction or a substitute for user judgment.

## Dataset, source, license, and limitations

`static/sample_tasks.csv` is a small, **synthetic** dataset authored for this project. The names and tasks are fictional; no personal or third-party task records are included. It is offered under **CC0 1.0 Universal** for reuse. The file is a downloadable example and is not automatically imported into users' accounts.

The sample has only six hand-authored rows and is not representative, validated, or suitable for training or evaluating an ML model. Its priorities and dates are examples, not ground truth. MS-LaTTE was not used: its task-context/time annotations do not provide a universal priority label, so this app does not claim to train on it.

## Tests

The pytest suite covers empty accounts, duplicate titles, invalid priority/status/importance/dates/effort, overdue filtering, task ownership, and completing a task. Run it with `python -m pytest`.

## GitHub handoff

To publish this project, initialize Git, review the files, create meaningful commits, create a GitHub repository, and push the branch. Add `malaikarajpoot523@gmail.com` as a collaborator from the repository's **Settings → Collaborators** page; GitHub must accept the invitation before access is granted. No remote repository, GitHub credentials, push, collaborator invitation, or invitation evidence was available in this workspace, so none is claimed as completed.
