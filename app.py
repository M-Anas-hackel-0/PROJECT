import os
import re
import secrets
from datetime import date, datetime, timedelta

from flask import Flask, jsonify, render_template, request, session
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import UniqueConstraint
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash


db = SQLAlchemy()
csrf = CSRFProtect()
login_manager = LoginManager()

STATUSES = ("Pending", "In Progress", "Completed")
PRIORITIES = ("Low", "Medium", "High", "Critical")
CATEGORIES = ("Assignment", "Coding", "Exam", "Meeting", "Personal", "Other")
MAX_EFFORT_HOURS = 500


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(254), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    tasks = db.relationship(
        "Task", backref="owner", cascade="all, delete-orphan", lazy=True
    )


class Task(db.Model):
    __table_args__ = (
        UniqueConstraint("user_id", "normalized_title", name="uq_user_task_title"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    title = db.Column(db.String(120), nullable=False)
    normalized_title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(2000), nullable=False, default="")
    category = db.Column(db.String(30), nullable=False)
    priority = db.Column(db.String(20), nullable=False)
    importance = db.Column(db.Integer, nullable=False)
    due_date = db.Column(db.Date, nullable=True)
    estimated_hours = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Pending")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@login_manager.unauthorized_handler
def unauthorized():
    return jsonify(error="Please log in to continue."), 401


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        SQLALCHEMY_DATABASE_URI=os.environ.get(
            "DATABASE_URL",
            "sqlite:///" + os.path.join(app.instance_path, "tasks.sqlite3"),
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "").lower() == "true",
        REMEMBER_COOKIE_HTTPONLY=True,
        REMEMBER_COOKIE_SAMESITE="Lax",
        WTF_CSRF_HEADERS=["X-CSRFToken", "X-CSRF-Token"],
        MAX_CONTENT_LENGTH=64 * 1024,
    )
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        db.create_all()

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/session")
    def session_info():
        if current_user.is_authenticated:
            return jsonify(
                authenticated=True,
                username=current_user.username,
                email=current_user.email,
            )
        return jsonify(authenticated=False)

    @app.post("/api/auth/register")
    def register():
        data = json_body()
        if data is None:
            return jsonify(error="Send a JSON request body."), 400
        username = clean_string(data.get("username"), 50)
        email = clean_string(data.get("email"), 254).lower()
        password = data.get("password")
        if not username:
            return jsonify(error="Enter a username."), 400
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return jsonify(error="Enter a valid email address."), 400
        if not isinstance(password, str) or not 12 <= len(password) <= 128:
            return jsonify(error="Password must be 12 to 128 characters."), 400

        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password, method="scrypt"),
        )
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify(error="An account with that email already exists."), 409
        session.clear()
        login_user(user)
        return jsonify(ok=True), 201

    @app.post("/api/auth/login")
    def login():
        data = json_body()
        if data is None:
            return jsonify(error="Send a JSON request body."), 400
        email = clean_string(data.get("email"), 254).lower()
        password = data.get("password")
        user = User.query.filter_by(email=email).first()
        if (
            user is None
            or not isinstance(password, str)
            or not check_password_hash(user.password_hash, password)
        ):
            return jsonify(error="Email or password is incorrect."), 401
        session.clear()
        login_user(user)
        return jsonify(ok=True)

    @app.post("/api/auth/logout")
    @login_required
    def logout():
        logout_user()
        return jsonify(ok=True)

    @app.get("/api/tasks")
    @login_required
    def list_tasks():
        query = Task.query.filter_by(user_id=current_user.id)
        category = request.args.get("category", "")
        status = request.args.get("status", "")
        priority = request.args.get("priority", "")
        due = request.args.get("due", "")
        search = request.args.get("q", "").strip().lower()

        if category in CATEGORIES:
            query = query.filter_by(category=category)
        if status in STATUSES:
            query = query.filter_by(status=status)
        if priority in PRIORITIES:
            query = query.filter_by(priority=priority)
        tasks = query.all()
        today = date.today()
        if due == "overdue":
            tasks = [
                task for task in tasks
                if task.due_date and task.due_date < today and task.status != "Completed"
            ]
        elif due == "upcoming":
            end_date = today + timedelta(days=7)
            tasks = [
                task for task in tasks
                if task.due_date and today <= task.due_date <= end_date
                and task.status != "Completed"
            ]
        if search:
            tasks = [
                task for task in tasks
                if search in task.title.lower()
                or search in task.description.lower()
            ]
        tasks.sort(key=lambda task: (task.due_date is None, task.due_date or date.max))
        return jsonify(tasks=[serialize_task(task) for task in tasks])

    @app.get("/api/summary")
    @login_required
    def summary():
        tasks = Task.query.filter_by(user_id=current_user.id).all()
        today = date.today()
        open_tasks = [task for task in tasks if task.status != "Completed"]
        counts = {status: sum(task.status == status for task in tasks) for status in STATUSES}
        return jsonify(
            total=len(tasks),
            counts=counts,
            overdue=sum(
                task.due_date is not None and task.due_date < today
                for task in open_tasks
            ),
            upcoming=sum(
                task.due_date is not None and today <= task.due_date <= today + timedelta(days=7)
                for task in open_tasks
            ),
            workload_hours=round(sum(task.estimated_hours for task in open_tasks), 1),
        )

    @app.post("/api/tasks")
    @login_required
    def create_task():
        data = json_body()
        if data is None:
            return jsonify(error="Send a JSON request body."), 400
        values, error = validate_task(data)
        if error:
            return jsonify(error=error), 400
        task = Task(
            user_id=current_user.id,
            title=values["title"],
            normalized_title=values["title"].casefold(),
            description=values["description"],
            category=values["category"],
            priority=values["priority"],
            importance=values["importance"],
            due_date=values["due_date"],
            estimated_hours=values["estimated_hours"],
            status=values["status"],
        )
        db.session.add(task)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify(error="You already have a task with that title."), 409
        return jsonify(task=serialize_task(task)), 201

    @app.patch("/api/tasks/<int:task_id>")
    @login_required
    def update_task(task_id):
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
        data = json_body()
        if data is None:
            return jsonify(error="Send a JSON request body."), 400
        fields = {
            "title", "description", "category", "priority", "importance",
            "due_date", "estimated_hours", "status",
        }
        if not data or set(data) - fields:
            return jsonify(error="Provide one or more valid task fields."), 400
        candidate = {
            "title": data.get("title", task.title),
            "description": data.get("description", task.description),
            "category": data.get("category", task.category),
            "priority": data.get("priority", task.priority),
            "importance": data.get("importance", task.importance),
            "due_date": data.get(
                "due_date", task.due_date.isoformat() if task.due_date else ""
            ),
            "estimated_hours": data.get("estimated_hours", task.estimated_hours),
            "status": data.get("status", task.status),
        }
        values, error = validate_task(candidate)
        if error:
            return jsonify(error=error), 400
        for field, value in values.items():
            setattr(task, field, value)
        task.normalized_title = values["title"].casefold()
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify(error="You already have a task with that title."), 409
        return jsonify(task=serialize_task(task))

    @app.delete("/api/tasks/<int:task_id>")
    @login_required
    def delete_task(task_id):
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
        db.session.delete(task)
        db.session.commit()
        return jsonify(ok=True)

    return app


def json_body():
    if not request.is_json:
        return None
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else None


def clean_string(value, limit):
    return value.strip()[:limit] if isinstance(value, str) else ""


def validate_task(data):
    title = clean_string(data.get("title"), 120)
    description = data.get("description", "")
    category = data.get("category")
    priority = data.get("priority")
    status = data.get("status", "Pending")
    importance = data.get("importance", 3)
    effort = data.get("estimated_hours")
    raw_due_date = data.get("due_date", "")

    if not title:
        return None, "A task title is required."
    if not isinstance(description, str) or len(description) > 2000:
        return None, "Description must be at most 2,000 characters."
    if category not in CATEGORIES:
        return None, "Choose a valid category."
    if priority not in PRIORITIES:
        return None, "Choose a valid priority."
    if status not in STATUSES:
        return None, "Choose a valid status."
    if isinstance(importance, bool) or not isinstance(importance, int) or not 1 <= importance <= 5:
        return None, "Importance must be a whole number from 1 to 5."
    if isinstance(effort, bool) or not isinstance(effort, (int, float)):
        return None, "Estimated effort must be a number of hours."
    if not 0.25 <= effort <= MAX_EFFORT_HOURS:
        return None, "Estimated effort must be between 0.25 and 500 hours."
    if raw_due_date in (None, ""):
        due_date = None
    elif isinstance(raw_due_date, str):
        try:
            due_date = date.fromisoformat(raw_due_date)
        except ValueError:
            return None, "Due date must be a valid ISO date."
    else:
        return None, "Due date must be a valid ISO date."

    return {
        "title": title,
        "description": description.strip(),
        "category": category,
        "priority": priority,
        "importance": importance,
        "due_date": due_date,
        "estimated_hours": round(float(effort), 2),
        "status": status,
    }, None


def recommendation_for(task, today=None):
    today = today or date.today()
    if task.due_date is None:
        urgency, urgency_reason = 20, "No deadline is set"
    else:
        days_left = (task.due_date - today).days
        if days_left < 0:
            urgency, urgency_reason = 100, f"Overdue by {abs(days_left)} day(s)"
        elif days_left == 0:
            urgency, urgency_reason = 95, "Due today"
        elif days_left <= 1:
            urgency, urgency_reason = 90, "Due within 1 day"
        elif days_left <= 3:
            urgency, urgency_reason = 75, f"Due in {days_left} days"
        elif days_left <= 7:
            urgency, urgency_reason = 60, f"Due in {days_left} days"
        elif days_left <= 14:
            urgency, urgency_reason = 45, f"Due in {days_left} days"
        else:
            urgency, urgency_reason = 30, f"Due in {days_left} days"

    effort = task.estimated_hours
    effort_score = 20 if effort <= 1 else 40 if effort <= 3 else 60 if effort <= 8 else 80 if effort <= 16 else 100
    category_scores = {
        "Assignment": 90, "Coding": 85, "Exam": 100,
        "Meeting": 65, "Personal": 60, "Other": 70,
    }
    category_score = category_scores[task.category]
    score = round(
        urgency * 0.4
        + task.importance * 20 * 0.3
        + effort_score * 0.2
        + category_score * 0.1
    )
    priority = "Critical" if score >= 85 else "High" if score >= 65 else "Medium" if score >= 45 else "Low"
    reasons = [
        urgency_reason,
        f"Importance {task.importance}/5",
        f"{effort:g} estimated hour(s) means more lead time is needed"
        if effort > 8 else f"{effort:g} estimated hour(s) of work",
        f"{task.category} category factor: {category_score}/100",
    ]
    return {"priority": priority, "score": score, "reasons": reasons}


def serialize_task(task):
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "category": task.category,
        "priority": task.priority,
        "importance": task.importance,
        "due_date": task.due_date.isoformat() if task.due_date else None,
        "estimated_hours": task.estimated_hours,
        "status": task.status,
        "recommendation": recommendation_for(task),
        "created_at": task.created_at.isoformat(),
    }


app = create_app()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "").lower() == "true")
