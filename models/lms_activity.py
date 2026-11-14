from models.database import db


class LMSActivity(db.Model):

    __tablename__ = "lms_activities"

    activity_id = db.Column(db.String(30), primary_key=True)

    student_id = db.Column(
        db.String(20),
        db.ForeignKey("students.student_id"),
        nullable=False
    )

    enrollment_id = db.Column(
        db.String(60),
        db.ForeignKey("enrollments.enrollment_id"),
        nullable=True
    )

    activity_type = db.Column(db.String(30), nullable=False)

    activity_value = db.Column(db.Float, nullable=True)

    activity_timestamp = db.Column(db.DateTime, nullable=False)

    duration_minutes = db.Column(db.Float, nullable=True)