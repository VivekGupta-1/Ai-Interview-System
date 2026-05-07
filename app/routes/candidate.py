from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from ..models.db import db, User, Question, Interview, Answer
from ..services.evaluator import evaluate_answer, calculate_score, generate_feedback

candidate_bp = Blueprint("candidate", __name__)


def _require_candidate():
    if "user_id" not in session or session.get("user_role") == "admin":
        return redirect(url_for("auth.login"))
    return None


@candidate_bp.route("/dashboard")
def dashboard():
    redir = _require_candidate()
    if redir:
        return redir
    interviews = (
        Interview.query.filter_by(user_id=session["user_id"])
        .order_by(Interview.created_at.desc())
        .all()
    )
    user = User.query.get(session["user_id"])
    return render_template("candidate/dashboard.html", interviews=interviews, user=user)


@candidate_bp.route("/select-role")
def select_role():
    redir = _require_candidate()
    if redir:
        return redir
    roles = (
        db.session.query(Question.job_role)
        .distinct()
        .order_by(Question.job_role)
        .all()
    )
    roles = [r[0] for r in roles]
    role_counts = {}
    for role in roles:
        role_counts[role] = Question.query.filter_by(job_role=role).count()
    return render_template("candidate/select_role.html", roles=roles, role_counts=role_counts)


@candidate_bp.route("/start-interview/<path:role>")
def start_interview(role):
    redir = _require_candidate()
    if redir:
        return redir

    questions = Question.query.filter_by(job_role=role).order_by(Question.id).all()
    if not questions:
        flash("No questions found for this role.", "danger")
        return redirect(url_for("candidate.select_role"))

    interview = Interview(user_id=session["user_id"], job_role=role)
    interview.set_question_ids([q.id for q in questions])
    interview.current_question_index = 0
    db.session.add(interview)
    db.session.commit()

    session["interview_id"] = interview.id
    return redirect(url_for("candidate.interview_question"))


@candidate_bp.route("/interview/question", methods=["GET", "POST"])
def interview_question():
    interview_id = session.get("interview_id")
    if not interview_id:
        return redirect(url_for("candidate.select_role"))

    interview = Interview.query.get(interview_id)
    if not interview or interview.user_id != session.get("user_id"):
        session.pop("interview_id", None)
        return redirect(url_for("candidate.select_role"))

    if interview.status == "completed":
        return redirect(url_for("candidate.interview_result", interview_id=interview.id))

    q_ids = interview.get_question_ids()
    curr = interview.current_question_index

    if curr >= len(q_ids):
        return redirect(url_for("candidate.interview_submit"))

    question = Question.query.get(q_ids[curr])
    if not question:
        return redirect(url_for("candidate.select_role"))

    if request.method == "POST":
        answer_text = request.form.get("answer", "").strip()
        input_mode = request.form.get("input_mode", "text")
        score, similarity = evaluate_answer(answer_text, question.model_answer)

        answer = Answer(
            interview_id=interview.id,
            question_id=question.id,
            answer_text=answer_text,
            score=score,
            similarity=similarity,
            input_mode=input_mode,
        )
        db.session.add(answer)
        interview.current_question_index = curr + 1
        db.session.commit()
        return redirect(url_for("candidate.interview_question"))

    return render_template(
        "candidate/interview.html",
        question=question,
        current=curr + 1,
        total=len(q_ids),
        interview=interview,
    )


@candidate_bp.route("/interview/submit")
def interview_submit():
    interview_id = session.get("interview_id")
    if not interview_id:
        return redirect(url_for("candidate.select_role"))

    interview = Interview.query.get(interview_id)
    if not interview:
        return redirect(url_for("candidate.select_role"))

    if interview.status != "completed":
        answers = interview.answers.all()
        total_score, percentage = calculate_score(answers)
        feedback = generate_feedback(percentage, answers)

        interview.total_score = total_score
        interview.percentage = percentage
        interview.feedback = feedback
        interview.status = "completed"
        interview.completed_at = datetime.utcnow()
        db.session.commit()

    session.pop("interview_id", None)
    return redirect(url_for("candidate.interview_result", interview_id=interview.id))


@candidate_bp.route("/result/<int:interview_id>")
def interview_result(interview_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    interview = Interview.query.get_or_404(interview_id)
    if interview.user_id != session["user_id"] and session.get("user_role") != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("candidate.dashboard"))

    answers = interview.answers.order_by(Answer.id).all()
    enriched = [{"question": a.question, "answer": a} for a in answers]
    return render_template(
        "candidate/result.html", interview=interview, enriched=enriched
    )


# API: voice transcript evaluate (AJAX endpoint)
@candidate_bp.route("/api/evaluate-voice", methods=["POST"])
def evaluate_voice():
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.get_json()
    transcript = data.get("transcript", "")
    model_answer = data.get("model_answer", "")
    score, similarity = evaluate_answer(transcript, model_answer)
    return jsonify({"score": score, "similarity": round(similarity * 100, 1)})
