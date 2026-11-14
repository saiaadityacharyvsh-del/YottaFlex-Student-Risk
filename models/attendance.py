from models.database import db


class AttendanceEvent(db.Model):

    __tablename__ = "attendance_events"

    attendance_id = db.Column(db.String(100), primary_key=True)

    enrollment_id = db.Column(
        db.String(60),
        db.ForeignKey("enrollments.enrollment_id"),
        nullable=False
    )

    attendance_date = db.Column(db.Date, nullable=False)

    attendance_status = db.Column(db.String(20), nullable=False)

    recorded_at = db.Column(db.DateTime, nullable=False)

    __table_args__ = (
        db.UniqueConstraint(
            "enrollment_id",
            "attendance_date",
            name="unique_enrollment_attendance_date"
        ),
    )