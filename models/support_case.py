from models.database import db


class SupportCase(db.Model):

    __tablename__ = "support_cases"

    case_id = db.Column(db.String(30), primary_key=True)

    student_id = db.Column(
        db.String(20),
        db.ForeignKey("students.student_id"),
        nullable=False
    )

    case_type = db.Column(db.String(30), nullable=False)

    description = db.Column(db.Text, nullable=True)

    priority = db.Column(db.String(20), nullable=False, default="medium")

    status = db.Column(db.String(20), nullable=False, default="open")

    opened_at = db.Column(db.DateTime, nullable=False)

    closed_at = db.Column(db.DateTime, nullable=True)