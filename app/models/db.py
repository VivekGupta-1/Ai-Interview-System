from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="candidate")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    interviews = db.relationship("Interview", back_populates="user", lazy="dynamic")

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def interview_count(self):
        return self.interviews.filter_by(status="completed").count()

    @property
    def avg_score(self):
        from sqlalchemy import func
        result = db.session.query(func.avg(Interview.percentage))\
            .filter_by(user_id=self.id, status="completed").scalar()
        return round(result, 1) if result else 0.0

    def __repr__(self):
        return f"<User {self.email}>"


class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    job_role = db.Column(db.String(100), nullable=False, index=True)
    question_text = db.Column(db.Text, nullable=False)
    model_answer = db.Column(db.Text, nullable=False)
    difficulty = db.Column(db.String(20), nullable=False, default="medium")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    answers = db.relationship("Answer", back_populates="question", lazy="dynamic")

    def __repr__(self):
        return f"<Question {self.id} [{self.job_role}]>"


class Interview(db.Model):
    __tablename__ = "interviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    job_role = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="in_progress")
    total_score = db.Column(db.Float, default=0.0)
    percentage = db.Column(db.Float, default=0.0)
    feedback = db.Column(db.Text, default="")
    current_question_index = db.Column(db.Integer, default=0)
    question_ids = db.Column(db.Text, default="")  # comma-separated
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship("User", back_populates="interviews")
    answers = db.relationship(
        "Answer", back_populates="interview",
        lazy="dynamic", cascade="all, delete-orphan"
    )

    def get_question_ids(self):
        if not self.question_ids:
            return []
        return [int(x) for x in self.question_ids.split(",") if x.strip()]

    def set_question_ids(self, ids: list):
        self.question_ids = ",".join(str(i) for i in ids)

    @property
    def grade(self):
        pct = self.percentage
        if pct >= 85: return "A+"
        elif pct >= 75: return "A"
        elif pct >= 65: return "B+"
        elif pct >= 55: return "B"
        elif pct >= 45: return "C"
        else: return "F"

    @property
    def badge_color(self):
        pct = self.percentage
        if pct >= 75: return "success"
        elif pct >= 50: return "warning"
        else: return "danger"

    def __repr__(self):
        return f"<Interview {self.id} user={self.user_id}>"


class Answer(db.Model):
    __tablename__ = "answers"

    id = db.Column(db.Integer, primary_key=True)
    interview_id = db.Column(db.Integer, db.ForeignKey("interviews.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    answer_text = db.Column(db.Text, default="")
    score = db.Column(db.Float, default=0.0)
    similarity = db.Column(db.Float, default=0.0)
    input_mode = db.Column(db.String(20), default="text")  # text or voice

    interview = db.relationship("Interview", back_populates="answers")
    question = db.relationship("Question", back_populates="answers")

    def __repr__(self):
        return f"<Answer interview={self.interview_id} q={self.question_id}>"
