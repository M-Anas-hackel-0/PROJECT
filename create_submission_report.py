from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


OUTPUT = "submission_assets/Daymark_Technical_Project_Report.docx"


def set_cell_text(cell, text, bold=False):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(text)
    run.bold = bold
    return paragraph


def add_heading(doc, text, level=1):
    paragraph = doc.add_heading(text, level=level)
    paragraph.paragraph_format.keep_with_next = True
    return paragraph


def add_bullets(doc, items):
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def add_numbered(doc, items):
    for item in items:
        doc.add_paragraph(item, style="List Number")


def add_picture(doc, path, width=6.2, caption=None):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    run.add_picture(path, width=Inches(width))
    if caption:
        caption_p = doc.add_paragraph(caption)
        caption_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in caption_p.runs:
            run.italic = True
            run.font.size = Pt(9)


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)
section.left_margin = Inches(0.75)
section.right_margin = Inches(0.75)

style = doc.styles["Normal"]
style.font.name = "Aptos"
style.font.size = Pt(10)
style.paragraph_format.space_after = Pt(5)

header = section.header.paragraphs[0]
header.text = "Daymark — AI Smart Task Planner"
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer.add_run("Technical Project Report | ")
add_page_number(footer)

# Page 1
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("DAYMARK")
run.bold = True
run.font.size = Pt(26)
subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run("AI Smart Task Planner")
run.font.size = Pt(18)
run.bold = True
doc.add_paragraph()

cover = [
    ("Student Name", "[STUDENT NAME]"),
    ("Roll Number", "[ROLL NUMBER]"),
    ("Assigned Model", "[ASSIGNED MODEL / COURSE MODEL]"),
    ("Course", "[COURSE NAME]"),
    ("Semester", "[SEMESTER]"),
    ("Instructor", "[INSTRUCTOR NAME]"),
    ("Submission Date", "29 December 2026"),
    ("GitHub Repository", "[GITHUB REPOSITORY URL — TO BE ADDED]"),
]
table = doc.add_table(rows=len(cover), cols=2)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.style = "Table Grid"
for row, (label, value) in zip(table.rows, cover):
    set_cell_text(row.cells[0], label, True)
    set_cell_text(row.cells[1], value)

doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Practical Project Technical Report").bold = True
doc.add_page_break()

# Page 2
add_heading(doc, "Table of Contents")
toc_items = [
    "1. Abstract and Project Overview",
    "2. Problem Statement, Aim and Measurable Objectives",
    "3. Scope, Target Users and Use Cases",
    "4. Dataset Description",
    "5. Tools, Libraries and Technologies",
    "6. AI Methodology",
    "7. System Architecture",
    "8. Database Design",
    "9. UI/UX Design",
    "10. Implementation",
    "11. Testing and Evaluation",
    "12. Limitations, Privacy, Security and Ethics",
    "13. Future Improvements",
    "14. Conclusion",
    "15. References and Appendices",
]
add_numbered(doc, toc_items)
doc.add_page_break()

# Page 3
add_heading(doc, "1. Abstract and Project Overview")
doc.add_paragraph(
    "Daymark is a responsive private task-planning web application built with Python and Flask. "
    "It allows an authenticated student or small-project team member to create, edit, search, filter, "
    "complete and delete personal tasks. The system calculates a transparent priority recommendation "
    "from deadline urgency, importance, estimated effort and category. It does not use a trained machine "
    "learning model or external AI API."
)
doc.add_paragraph(
    "The implementation uses Flask for server-side routes, Flask-Login for session authentication, "
    "Flask-SQLAlchemy for database access, Flask-WTF for CSRF protection and SQLite for local persistence. "
    "A vanilla HTML, CSS and JavaScript interface communicates with JSON APIs. The project was run locally "
    "at http://127.0.0.1:5000, and 11 automated pytest cases passed in the final test run."
)
add_heading(doc, "Project Overview", 2)
add_bullets(doc, [
    "Purpose: organize deadlines and remaining effort clearly.",
    "Primary users: students and small project teams.",
    "Recommendation: deterministic weighted score shown with reasons.",
    "Privacy: task records are owned by and isolated to individual accounts.",
])
doc.add_page_break()

# Page 4
add_heading(doc, "2. Problem Statement, Aim and Measurable Objectives")
add_heading(doc, "Problem Statement", 2)
doc.add_paragraph(
    "Students often maintain tasks across several applications and struggle to determine which work is "
    "most urgent. Without a unified view, overdue tasks, estimated workload and priorities can be missed."
)
add_heading(doc, "Aim", 2)
doc.add_paragraph(
    "To build a reliable, private, explainable task dashboard that helps a user decide what to work on next "
    "without presenting a recommendation as a guaranteed AI prediction."
)
add_heading(doc, "Measurable Objectives", 2)
objectives = [
    "Support account registration and login with password hashing.",
    "Persist at least task title, description, category, priority, importance, due date, effort and status.",
    "Reject invalid fields and duplicate titles within one account.",
    "Provide search and category, status, priority and deadline filters.",
    "Calculate a 0–100 score and explain the recommendation factors.",
    "Restrict all task operations to the authenticated owner.",
    "Pass the complete automated test suite.",
]
add_bullets(doc, objectives)
doc.add_page_break()

# Page 5
add_heading(doc, "3. Scope, Target Users and Use Cases")
add_heading(doc, "In Scope", 2)
add_bullets(doc, [
    "Local account-based authentication.",
    "Create, read, update and delete operations for tasks.",
    "Dashboard summary counts and workload estimates.",
    "Overdue and upcoming-seven-day views.",
    "Deterministic task prioritization.",
    "Responsive browser interface.",
])
add_heading(doc, "Out of Scope", 2)
add_bullets(doc, [
    "Team sharing and collaborative reassignment.",
    "Email, push or background notifications.",
    "External AI models or paid APIs.",
    "Cloud synchronization and production deployment.",
    "Machine-learning training and model evaluation.",
])
add_heading(doc, "Target Users and Use Cases", 2)
table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
for i, text in enumerate(["User", "Use case", "Expected outcome"]):
    set_cell_text(table.rows[0].cells[i], text, True)
for values in [
    ("Student", "Add an assignment with deadline and effort", "Dashboard shows urgency and workload"),
    ("Project member", "Filter coding tasks and mark progress", "Clear next-step list"),
    ("Returning user", "Log in and review overdue work", "Private account-specific task list"),
]:
    row = table.add_row()
    for i, value in enumerate(values):
        set_cell_text(row.cells[i], value)
doc.add_page_break()

# Page 6
add_heading(doc, "4. Dataset Description")
doc.add_paragraph(
    "The project does not train an AI model and does not collect a real student dataset. "
    "It includes one small synthetic example file, static/sample_tasks.csv, created for the project "
    "and not automatically imported into a user's account."
)
data = [
    ("Title", "Daymark Synthetic Task Examples"),
    ("Source", "Project-authored synthetic data"),
    ("External source URL", "No external dataset source; license: https://creativecommons.org/publicdomain/zero/1.0/"),
    ("Creator", "[STUDENT NAME / PROJECT AUTHOR]"),
    ("License", "CC0 1.0 Universal"),
    ("Access date", "29 December 2026"),
    ("Record count", "6 rows"),
]
table = doc.add_table(rows=len(data), cols=2)
table.style = "Table Grid"
for i, (label, value) in enumerate(data):
    set_cell_text(table.rows[i].cells[0], label, True)
    set_cell_text(table.rows[i].cells[1], value)

add_heading(doc, "Fields and Sample Records", 2)
doc.add_paragraph(
    "Fields: task_id, title, description, category, priority, due_date, "
    "estimated_effort_hours, status, and owner."
)
table = doc.add_table(rows=1, cols=5)
table.style = "Table Grid"
for i, text in enumerate(["title", "category", "priority", "due_date", "hours"]):
    set_cell_text(table.rows[0].cells[i], text, True)
for values in [
    ("Prepare lab report", "Assignment", "High", "2026-12-31", "3"),
    ("Fix navigation bug", "Coding", "Medium", "2027-01-03", "2"),
    ("Review lecture notes", "Exam", "High", "2027-01-05", "1.5"),
]:
    row = table.add_row()
    for i, value in enumerate(values):
        set_cell_text(row.cells[i], value)
doc.add_paragraph(
    "Cleaning and limitations: names and tasks are fictional. Dates and priorities are examples, not "
    "ground truth. The file is too small and nonrepresentative for model training or statistical evaluation."
)
doc.add_page_break()

# Page 7
add_heading(doc, "5. Tools, Libraries and Technologies")
tools = [
    ("Python", "3.14.11", "Application language; installed project runtime"),
    ("Flask", "3.1.3", "Routes, templates, session and JSON responses"),
    ("Flask-Login", "0.6.3", "Login state and user-loading support"),
    ("Flask-SQLAlchemy", "3.1.1", "ORM integration and database session"),
    ("SQLAlchemy", "2.1.10", "Database models and constraints"),
    ("Flask-WTF", "1.3.0", "CSRF protection"),
    ("pytest", "8.4.2", "Automated API and validation tests"),
    ("SQLite", "bundled", "Local persistent relational database"),
    ("HTML/CSS/JavaScript", "browser-native", "Responsive UI and API interaction"),
]
table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
for i, text in enumerate(["Name", "Version", "Purpose"]):
    set_cell_text(table.rows[0].cells[i], text, True)
for values in tools:
    row = table.add_row()
    for i, value in enumerate(values):
        set_cell_text(row.cells[i], value)
doc.add_paragraph(
    "Dependencies are declared in requirements.txt, and the project should be run inside a virtual "
    "environment. The requirements use compatible version ranges; the table shows versions observed "
    "during installation."
)
doc.add_page_break()

# Page 8
add_heading(doc, "6. AI Methodology")
doc.add_paragraph(
    "Important integrity statement: the priority feature is a classical, deterministic scoring rule, "
    "not a trained ML model, not an external AI API and not a prompt-based assistant. "
    "It provides an explainable recommendation that the user can override."
)
add_heading(doc, "Algorithm", 2)
doc.add_paragraph(
    "The final score is the weighted sum of: urgency 40%, importance 30%, effort 20%, and category 10%. "
    "Urgency is 20 for no deadline and rises to 100 for overdue tasks. Importance is converted from "
    "1–5 to 20–100. Effort scores are 20, 40, 60, 80 or 100 at successive thresholds. Category scores "
    "range from 60 to 100."
)
formula = (
    "Score = 0.40 × urgency + 0.30 × (importance × 20) "
    "+ 0.20 × effortScore + 0.10 × categoryScore"
)
box = doc.add_table(rows=1, cols=1)
box.style = "Table Grid"
set_cell_text(box.rows[0].cells[0], formula, True)
doc.add_paragraph(
    "Recommended priority is Critical at 85–100, High at 65–84, Medium at 45–64 and Low below 45."
)
add_heading(doc, "Why This Approach Was Selected", 2)
add_bullets(doc, [
    "Explainability: every returned score includes a human-readable reason.",
    "Offline operation: no API key, network call or usage cost is required.",
    "Determinism: the same inputs produce the same result.",
    "Fairness: protected personal attributes are not used.",
])
doc.add_page_break()

# Page 9
add_heading(doc, "7. System Architecture")
architecture = [
    "Browser UI",
    "HTML/CSS/JavaScript",
    "JSON API",
    "Flask routes",
    "Validation and recommendation logic",
    "SQLAlchemy models",
    "SQLite database",
]
for i, item in enumerate(architecture):
    doc.add_paragraph(item, style="List Number")
doc.add_paragraph(
    "Architecture description: the browser renders the login and dashboard pages. JavaScript sends "
    "authenticated fetch requests to Flask JSON endpoints. Flask validates inputs and applies owner "
    "filters before SQLAlchemy performs database operations. Responses are serialized and rendered "
    "without a separate frontend build tool."
)
add_heading(doc, "Main API Modules", 2)
table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
for i, text in enumerate(["Area", "Endpoints", "Behavior"]):
    set_cell_text(table.rows[0].cells[i], text, True)
for values in [
    ("Session", "GET /api/session", "Returns authentication state"),
    ("Auth", "POST /api/auth/register, /login, /logout", "Creates or checks account"),
    ("Tasks", "GET/POST/PATCH/DELETE /api/tasks[/id]", "CRUD with ownership checks"),
    ("Summary", "GET /api/summary", "Counts, overdue, upcoming and workload"),
]:
    row = table.add_row()
    for i, value in enumerate(values):
        set_cell_text(row.cells[i], value)
doc.add_page_break()

# Page 10
add_heading(doc, "8. Database Design")
doc.add_paragraph(
    "SQLite is selected for a portable local prototype. The default database file is "
    "instance/tasks.sqlite3. The DATABASE_URL environment variable allows an alternate SQLAlchemy URL."
)
add_heading(doc, "User Table", 2)
table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
for i, text in enumerate(["Column", "Type", "Purpose"]):
    set_cell_text(table.rows[0].cells[i], text, True)
for values in [
    ("id", "Integer", "Primary key"),
    ("username", "String(50)", "Display name"),
    ("email", "String(254)", "Unique login identifier"),
    ("password_hash", "String(256)", "Scrypt password hash"),
]:
    row = table.add_row()
    for i, value in enumerate(values):
        set_cell_text(row.cells[i], value)
add_heading(doc, "Task Table", 2)
doc.add_paragraph(
    "Columns include id, user_id, title, normalized_title, description, category, priority, "
    "importance, due_date, estimated_hours, status and created_at. A unique constraint on "
    "(user_id, normalized_title) prevents case-insensitive duplicate task titles within an account."
)
doc.add_paragraph(
    "Ownership relationship: User.tasks is a cascading one-to-many relationship to Task.user_id. "
    "All task reads, updates and deletes include both task id and current_user.id."
)
doc.add_page_break()

# Page 11
add_heading(doc, "9. UI/UX Design")
add_heading(doc, "Design Principles", 2)
add_bullets(doc, [
    "Calm visual hierarchy: neutral colors and clear task cards.",
    "Immediate feedback: validation messages and overdue alerts.",
    "Responsive layout: desktop, tablet and mobile breakpoints.",
    "Accessible controls: labels, native form fields and ARIA live regions.",
    "Explainable output: recommendation score with individual reasons.",
])
add_picture(doc, "submission_assets/login_signup.png", 6.1, "Figure 1 — Login and signup interface")
doc.add_page_break()

# Page 12
add_heading(doc, "10. Implementation")
add_heading(doc, "Key Modules", 2)
key_modules = [
    ("app.py", "Application factory, models, authentication, APIs, validation and recommendation."),
    ("templates/index.html", "Login, dashboard, task dialog and summary markup."),
    ("static/app.js", "Session initialization, API calls, filtering and dynamic rendering."),
    ("static/styles.css", "Responsive visual layout and component states."),
    ("tests/test_app.py", "Automated Flask test client cases."),
]
table = doc.add_table(rows=1, cols=2)
table.style = "Table Grid"
set_cell_text(table.rows[0].cells[0], "File", True)
set_cell_text(table.rows[0].cells[1], "Purpose", True)
for name, purpose in key_modules:
    row = table.add_row()
    set_cell_text(row.cells[0], name)
    set_cell_text(row.cells[1], purpose)

add_heading(doc, "Important Code Excerpts", 2)
doc.add_paragraph(
    "Validation checks a title, category, priority, status, 1–5 importance, 0.25–500 effort hours "
    "and a valid ISO date before creating or updating a task."
)
doc.add_paragraph(
    "Password hashing uses Werkzeug's scrypt method, while login compares the submitted password "
    "against the stored hash. State-changing JSON requests require Flask-WTF CSRF headers."
)
doc.add_paragraph(
    "The serialized task includes a dynamically calculated recommendation and all user-facing "
    "task fields. No external AI service is called."
)
doc.add_page_break()

# Page 13
add_heading(doc, "11. Testing and Evaluation")
doc.add_paragraph(
    "Testing used pytest and Flask's test client with an isolated temporary SQLite database. "
    "A fixture created and removed the test database for every case."
)
tests = [
    ("Empty account", "No tasks and zero progress", "Passed"),
    ("Duplicate title", "Case-insensitive title rejected", "Passed"),
    ("Invalid fields", "Invalid priority, status, importance, date and effort rejected", "Passed"),
    ("Deadline filters", "Overdue and upcoming tasks separated", "Passed"),
    ("Authentication/CSRF", "Missing CSRF token is rejected", "Passed"),
    ("Task ownership", "Second account cannot read or delete first account's task", "Passed"),
    ("Completion", "Status and summary update after completion", "Passed"),
]
table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
for i, text in enumerate(["Test area", "Expected result", "Observed"]):
    set_cell_text(table.rows[0].cells[i], text, True)
for values in tests:
    row = table.add_row()
    for i, value in enumerate(values):
        set_cell_text(row.cells[i], value)
doc.add_paragraph("Final result: 11 tests passed, 0 failed. Seven SQLAlchemy deprecation warnings were observed.")
add_picture(doc, "submission_assets/dashboard_task_ai_output.png", 6.1, "Figure 2 — Dashboard and explainable AI output")
doc.add_page_break()

# Page 14
add_heading(doc, "12. Limitations, Privacy, Security and Ethics")
add_heading(doc, "Limitations", 2)
add_bullets(doc, [
    "The recommendation is a heuristic, not an intelligent or learned prediction.",
    "No team collaboration or cloud synchronization is implemented.",
    "The synthetic CSV is not for training or evaluation.",
    "SQLite and Flask's development server are suitable for local demonstration, not production.",
    "The README currently flags a datetime.utcnow() deprecation; behavior is valid but should be modernized.",
])
add_heading(doc, "Privacy and Security", 2)
add_bullets(doc, [
    "Passwords are never stored in plaintext; scrypt password hashes are used.",
    "CSRF protection protects state-changing requests.",
    "Cookies are HTTP-only and SameSite=Lax.",
    "Task queries include the authenticated user id.",
    "No real personal data is bundled.",
    "A persistent randomly generated secret and HTTPS should be used in deployment.",
])
add_heading(doc, "Ethical Considerations", 2)
doc.add_paragraph(
    "The system must not pressure users to treat scores as objective truth. It shows every reason and "
    "allows manual priority and status edits. It uses no protected attributes and does not infer ability "
    "or suitability from personal characteristics."
)
doc.add_page_break()

# Page 15
add_heading(doc, "13. Future Improvements")
add_bullets(doc, [
    "Add team sharing with explicit roles and audit logs.",
    "Add recurring tasks and calendar integration.",
    "Replace naive datetimes with timezone-aware datetimes.",
    "Add accessibility and cross-browser automated tests.",
    "Support PostgreSQL and container deployment.",
    "Export reports and workload summaries.",
    "Add optional, clearly labeled LLM assistance with cost, privacy and fallback controls.",
])
add_heading(doc, "Deployment Readiness", 2)
doc.add_paragraph(
    "Before Internet deployment, add a persistent SECRET_KEY, enable secure cookies under HTTPS, "
    "place the app behind a production WSGI server and reverse proxy, configure backups and restrict "
    "database permissions."
)
add_heading(doc, "GitHub and Submission Evidence", 2)
doc.add_paragraph(
    "GitHub Repository URL: [TO BE ADDED AFTER REPOSITORY CREATION]"
)
doc.add_paragraph(
    "Collaborator invitation screenshot: [ADD SCREENSHOT SHOWING PENDING OR ACCEPTED INVITATION]"
)
doc.add_paragraph(
    "Required instructor collaborator: malaikarajpoot523@gmail.com. The repository owner must sign in "
    "to GitHub, open Settings → Collaborators, add this email and retain the pending/accepted evidence "
    "without sharing a password or access token."
)
doc.add_page_break()

# Page 16
add_heading(doc, "14. Conclusion")
doc.add_paragraph(
    "The Daymark project demonstrates a complete local web application with authentication, relational "
    "data, CRUD operations, filtering, responsive UI and an explainable priority recommendation. "
    "The core implementation and tests confirm that account isolation, validation and status updates work "
    "as intended."
)
doc.add_paragraph(
    "The project should be described accurately as a deterministic task-planning application. It does not "
    "claim to use AI training or a deployed machine-learning model. This distinction is more technically "
    "honest and is appropriate for an explainable assistance feature."
)
add_heading(doc, "References", 2)
refs = [
    "Flask Documentation. https://flask.palletsprojects.com/",
    "Flask-Login Documentation. https://flask-login.readthedocs.io/",
    "Flask-SQLAlchemy Documentation. https://flask-sqlalchemy.readthedocs.io/",
    "Flask-WTF Documentation. https://flask-wtf.readthedocs.io/",
    "SQLAlchemy Documentation. https://www.sqlalchemy.org/",
    "pytest Documentation. https://docs.pytest.org/",
    "Creative Commons. CC0 1.0 Universal. https://creativecommons.org/publicdomain/zero/1.0/",
]
for i, ref in enumerate(refs, start=1):
    doc.add_paragraph(f"[{i}] {ref}")
doc.add_page_break()

# Page 17
add_heading(doc, "15. Appendices")
add_heading(doc, "Appendix A — Demo Account", 2)
doc.add_paragraph(
    "For local demonstration only: create a new account using a name, valid email and a password of at "
    "least 12 characters. A demonstration account is not part of source code and should not be submitted "
    "with a real password. Suggested demo email: demo.student@example.com."
)
add_heading(doc, "Appendix B — Submission Checklist", 2)
add_bullets(doc, [
    "Replace student name, roll number, model/course details and instructor fields.",
    "Insert the real GitHub repository URL.",
    "Insert the collaborator invitation screenshot.",
    "Verify README and requirements.txt are included.",
    "Exclude .venv, instance databases, caches and secrets.",
    "Rename the ZIP using RollNumber_StudentName_ProjectName.zip.",
])
add_heading(doc, "Appendix C — Installation and Run", 2)
code = (
    "py -m venv .venv\n"
    ".\\.venv\\Scripts\\Activate.ps1\n"
    "python -m pip install -r requirements.txt\n"
    "python app.py"
)
doc.add_paragraph(code)
doc.add_paragraph("Open http://127.0.0.1:5000.")

doc.save(OUTPUT)
print(OUTPUT)
