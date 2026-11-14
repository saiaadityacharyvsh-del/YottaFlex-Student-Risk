from models.database import db


class Student(db.Model):

    __tablename__ = "students"

    student_id = db.Column(db.String(20), primary_key=True)

    first_name = db.Column(db.String(50), nullable=False)

    last_name = db.Column(db.String(50), nullable=False)

    email = db.Column(db.String(100), unique=True, nullable=True)

    status = db.Column(db.String(20), nullable=False, default="active")