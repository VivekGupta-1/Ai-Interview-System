from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from sqlalchemy import func
from ..models.db import db, User, Question, Interview, Answer

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _require_admin():
    if session.get("user_role") != "admin":
        return redirect(url_for("auth.login"))
    return None


@admin_bp.route("/")
def dashboard():
    redir = _require_admin()
    if redir:
        return redir

    total_users = User.query.filter_by(role="candidate").count()
    total_interviews = Interview.query.filter_by(status="completed").count()
    total_questions = Question.query.count()
    avg = (
        db.session.query(func.avg(Interview.percentage))
        .filter_by(status="completed")
        .scalar()
    )
    avg_score_val = round(avg, 1) if avg else 0.0

    recent = (
        Interview.query.filter_by(status="completed")
        .order_by(Interview.completed_at.desc())
        .limit(8)
        .all()
    )

    # Score distribution for chart
    score_ranges = {
        "90-100": Interview.query.filter(Interview.percentage >= 90, Interview.status == "completed").count(),
        "75-89": Interview.query.filter(Interview.percentage >= 75, Interview.percentage < 90, Interview.status == "completed").count(),
        "60-74": Interview.query.filter(Interview.percentage >= 60, Interview.percentage < 75, Interview.status == "completed").count(),
        "45-59": Interview.query.filter(Interview.percentage >= 45, Interview.percentage < 60, Interview.status == "completed").count(),
        "0-44": Interview.query.filter(Interview.percentage < 45, Interview.status == "completed").count(),
    }

    # Role popularity
    role_stats = (
        db.session.query(Interview.job_role, func.count(Interview.id).label("cnt"))
        .filter_by(status="completed")
        .group_by(Interview.job_role)
        .order_by(func.count(Interview.id).desc())
        .all()
    )

    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_interviews=total_interviews,
        total_questions=total_questions,
        avg_score_val=avg_score_val,
        recent=recent,
        score_ranges=score_ranges,
        role_stats=role_stats,
    )


@admin_bp.route("/questions", methods=["GET", "POST"])
def questions():
    redir = _require_admin()
    if redir:
        return redir

    if request.method == "POST":
        action = request.form.get("action")
        if action == "add":
            jr = request.form.get("job_role", "").strip()
            qt = request.form.get("question_text", "").strip()
            ma = request.form.get("model_answer", "").strip()
            dif = request.form.get("difficulty", "medium")
            if jr and qt and ma:
                q = Question(job_role=jr, question_text=qt, model_answer=ma, difficulty=dif)
                db.session.add(q)
                db.session.commit()
                flash("Question added successfully.", "success")
            else:
                flash("All fields are required.", "danger")
        elif action == "edit":
            qid = request.form.get("question_id")
            q = Question.query.get(qid)
            if q:
                q.job_role = request.form.get("job_role", q.job_role).strip()
                q.question_text = request.form.get("question_text", q.question_text).strip()
                q.model_answer = request.form.get("model_answer", q.model_answer).strip()
                q.difficulty = request.form.get("difficulty", q.difficulty)
                db.session.commit()
                flash("Question updated.", "success")
        elif action == "delete":
            qid = request.form.get("question_id")
            q = Question.query.get(qid)
            if q:
                db.session.delete(q)
                db.session.commit()
                flash("Question deleted.", "success")

    search = request.args.get("q", "").strip()
    role_filter = request.args.get("role", "")
    diff_filter = request.args.get("diff", "")

    query = Question.query
    if search:
        query = query.filter(Question.question_text.ilike(f"%{search}%"))
    if role_filter:
        query = query.filter_by(job_role=role_filter)
    if diff_filter:
        query = query.filter_by(difficulty=diff_filter)

    all_questions = query.order_by(Question.job_role, Question.id).all()
    all_roles = [r[0] for r in db.session.query(Question.job_role).distinct().all()]
    return render_template(
        "admin/questions.html",
        questions=all_questions,
        all_roles=all_roles,
        search=search,
        role_filter=role_filter,
        diff_filter=diff_filter,
    )


@admin_bp.route("/users")
def users():
    redir = _require_admin()
    if redir:
        return redir

    search = request.args.get("q", "").strip()
    query = User.query.filter_by(role="candidate")
    if search:
        query = query.filter(
            (User.name.ilike(f"%{search}%")) | (User.email.ilike(f"%{search}%"))
        )
    all_users = query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=all_users, search=search)


@admin_bp.route("/reports")
def reports():
    redir = _require_admin()
    if redir:
        return redir

    search = request.args.get("q", "").strip()
    role_filter = request.args.get("role", "")

    query = (
        db.session.query(Interview, User)
        .join(User, Interview.user_id == User.id)
        .filter(Interview.status == "completed")
    )
    if search:
        query = query.filter(
            (User.name.ilike(f"%{search}%")) | (User.email.ilike(f"%{search}%"))
        )
    if role_filter:
        query = query.filter(Interview.job_role == role_filter)

    rows = query.order_by(Interview.completed_at.desc()).all()
    all_roles = [r[0] for r in db.session.query(Interview.job_role).distinct().all()]
    return render_template(
        "admin/reports.html",
        interviews=rows,
        all_roles=all_roles,
        search=search,
        role_filter=role_filter,
    )


@admin_bp.route("/report/<int:interview_id>")
def report_detail(interview_id):
    redir = _require_admin()
    if redir:
        return redir

    interview = Interview.query.get_or_404(interview_id)
    user = User.query.get(interview.user_id)
    answers = interview.answers.order_by(Answer.id).all()
    enriched = [{"question": a.question, "answer": a} for a in answers]
    return render_template(
        "admin/report_detail.html",
        interview=interview,
        user=user,
        enriched=enriched,
    )


@admin_bp.route("/api/stats")
def api_stats():
    redir = _require_admin()
    if redir:
        return jsonify({"error": "Unauthorized"}), 401
    # Last 7 days interview counts — simplified
    from datetime import datetime, timedelta
    labels = []
    data = []
    for i in range(6, -1, -1):
        day = datetime.utcnow().date() - timedelta(days=i)
        count = Interview.query.filter(
            Interview.status == "completed",
            func.date(Interview.completed_at) == day
        ).count()
        labels.append(day.strftime("%d %b"))
        data.append(count)
    return jsonify({"labels": labels, "data": data})
