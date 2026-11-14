
from flask import Flask
from config import Config
from models.database import db

# Import all database models
from models.student import Student
from models.course import Course
from models.enrollment import Enrollment
from models.attendance import AttendanceEvent
from models.assessment import Assessment
from models.assessment_result import AssessmentResult
from models.lms_activity import LMSActivity
from models.support_case import SupportCase
from models.intervention import Intervention
from models.outcome import Outcome

app = Flask(__name__)

# Load configuration
app.config.from_object(Config)

# Initialize database
db.init_app(app)


@app.route("/")
def home():
    return "YottaFlex Student Risk System is running!"


if __name__ == "__main__":

    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")

    app.run(debug=True)
