from models.database import db


class AssessmentResult(db.Model):

    __tablename__ = "assessment_results"

    result_id = db.Column(db.String(30), primary_key=True)

    assessment_id = db.Column(
        db.String(30),
        db.ForeignKey("assessments.assessment_id"),
        nullable=False
    )

    enrollment_id = db.Column(
        db.String(60),
        db.ForeignKey("enrollments.enrollment_id"),
        nullable=False
    )

    marks_obtained = db.Column(db.Float, nullable=True)

    result_status = db.Column(
        db.String(20),
        nullable=False,
        default="pending"
    )

    submitted_at = db.Column(db.DateTime, nullable=True)

    __table_args__ = (
        db.UniqueConstraint(
            "assessment_id",
            "enrollment_id",
            name="unique_assessment_enrollment"
        ),
    )