from models.database import db


class Outcome(db.Model):

    __tablename__ = "outcomes"

    outcome_id = db.Column(db.String(30), primary_key=True)

    student_id = db.Column(
        db.String(20),
        db.ForeignKey("students.student_id"),
        nullable=False
    )

    intervention_id = db.Column(
        db.String(30),
        db.ForeignKey("interventions.intervention_id"),
        nullable=True
    )

    outcome_type = db.Column(db.String(50), nullable=False)

    description = db.Column(db.Text, nullable=True)

    recorded_at = db.Column(db.DateTime, nullable=False)

    evaluation_date = db.Column(db.Date, nullable=True)