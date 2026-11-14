from models.database import db


class Assessment(db.Model):

    __tablename__ = "assessments"

    assessment_id = db.Column(db.String(30), primary_key=True)

    course_id = db.Column(
        db.String(20),
        db.ForeignKey("courses.course_id"),
        nullable=False
    )

    assessment_name = db.Column(db.String(100), nullable=False)

    assessment_type = db.Column(db.String(30), nullable=False)

    total_marks = db.Column(db.Float, nullable=False)

    assessment_date = db.Column(db.Date, nullable=False)

    status = db.Column(db.String(20), nullable=False, default="scheduled")