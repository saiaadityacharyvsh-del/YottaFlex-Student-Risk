from models.database import db


class Enrollment(db.Model):

    __tablename__ = "enrollments"

    enrollment_id = db.Column(db.String(60), primary_key=True)

    student_id = db.Column(
        db.String(20),
        db.ForeignKey("students.student_id"),
        nullable=False
    )

    course_id = db.Column(
        db.String(20),
        db.ForeignKey("courses.course_id"),
        nullable=False
    )

    term = db.Column(db.String(20), nullable=False)

    enrollment_date = db.Column(db.Date, nullable=False)

    end_date = db.Column(db.Date, nullable=True)

    status = db.Column(db.String(20), nullable=False, default="active")

    __table_args__ = (
        db.UniqueConstraint(
            "student_id",
            "course_id",
            "term",
            name="unique_student_course_term"
        ),
    )