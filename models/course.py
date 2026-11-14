from models.database import db


class Course(db.Model):

    __tablename__ = "courses"

    course_id = db.Column(db.String(20), primary_key=True)

    course_name = db.Column(db.String(100), nullable=False)

    department = db.Column(db.String(50), nullable=False)

    credits = db.Column(db.Integer, nullable=False)

    status = db.Column(db.String(20), nullable=False, default="active")