from models.database import db


class Intervention(db.Model):

    __tablename__ = "interventions"

    intervention_id = db.Column(db.String(30), primary_key=True)

    student_id = db.Column(
        db.String(20),
        db.ForeignKey("students.student_id"),
        nullable=False
    )

    case_id = db.Column(
        db.String(30),
        db.ForeignKey("support_cases.case_id"),
        nullable=True
    )

    intervention_type = db.Column(db.String(50), nullable=False)

    description = db.Column(db.Text, nullable=True)

    status = db.Column(db.String(20), nullable=False, default="planned")

    trigger_date = db.Column(db.Date, nullable=False)

    start_date = db.Column(db.Date, nullable=True)

    end_date = db.Column(db.Date, nullable=True)