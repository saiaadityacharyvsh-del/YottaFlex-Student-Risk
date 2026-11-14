import random
import pandas as pd
from faker import Faker
from datetime import date, datetime, timedelta

# Initialize Faker
fake = Faker()

# Fixed random seed for reproducibility
SEED = 20261022

random.seed(SEED)
Faker.seed(SEED)


import sys

# Dataset configuration
DATASET_MODE = sys.argv[1].lower() if len(sys.argv) > 1 else "starter"

if DATASET_MODE == "starter":
    NUM_STUDENTS = 100
    NUM_COURSES = 20
    NUM_ENROLLMENTS = 400

elif DATASET_MODE == "full":
    NUM_STUDENTS = 5000
    NUM_COURSES = 200
    NUM_ENROLLMENTS = 20000

else:
    raise ValueError(
        "Invalid dataset mode. Use 'starter' or 'full'."
    )


print("YottaFlex Data Generator Started!")
print("Random Seed:", SEED)
print("Students:", NUM_STUDENTS)
print("Courses:", NUM_COURSES)
print("Enrollments:", NUM_ENROLLMENTS)


# Generate student records
students = []

for i in range(1, NUM_STUDENTS + 1):

    student = {
        "student_id": f"STU-2026-{i:06d}",
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "email": fake.unique.email(),
        "status": random.choice(["active", "active", "active", "withdrawn"])
    }

    students.append(student)

# Convert records into a DataFrame
students_df = pd.DataFrame(students)

# Display first 5 students
print("\nFirst 5 Student Records:")
print(students_df.head())

print("\nTotal Students Generated:", len(students_df))


# Create output folder if it does not exist
import os

os.makedirs("data/generated", exist_ok=True)

# Export student records to CSV
students_df.to_csv(
    "data/generated/students.csv",
    index=False
)

print("\nStudent data exported successfully!")
print("File: data/generated/students.csv")




# Generate course records
courses = []

course_details = [
    ("Python Programming", "Computer Science"),
    ("Java Programming", "Computer Science"),
    ("Database Management", "Computer Science"),
    ("Data Structures", "Computer Science"),
    ("Web Development", "Computer Science"),
    ("Machine Learning", "Computer Science"),
    ("Artificial Intelligence", "Computer Science"),
    ("Cloud Computing", "Information Technology"),
    ("Computer Networks", "Information Technology"),
    ("Cyber Security", "Information Technology"),
    ("Software Engineering", "Computer Science"),
    ("Operating Systems", "Computer Science"),
    ("Data Analytics", "Data Science"),
    ("Deep Learning", "Data Science"),
    ("Statistics", "Mathematics"),
    ("Business Communication", "Management"),
    ("Project Management", "Management"),
    ("Digital Electronics", "Electronics"),
    ("Engineering Mathematics", "Mathematics"),
    ("Information Systems", "Information Technology")
]

course_levels = [
    "Foundation",
    "Intermediate",
    "Advanced",
    "Applied",
    "Professional",
    "Specialization",
    "Research",
    "Practicum",
    "Capstone"
]

for i in range(NUM_COURSES):

    # Use original course names first
    if i < len(course_details):
        course_name, department = course_details[i]

    # Generate additional courses when needed
    else:
        base_name, department = course_details[
            i % len(course_details)
        ]

        level = course_levels[
            (i // len(course_details)) - 1
        ]

        course_name = f"{base_name} - {level}"

    course = {
        "course_id": f"CRS-{i + 1:06d}",
        "course_name": course_name,
        "department": department,
        "credits": random.choice([2, 3, 4]),
        "status": "active"
    }

    courses.append(course)


# Convert records into a DataFrame
courses_df = pd.DataFrame(courses)

# Export course records to CSV
courses_df.to_csv(
    "data/generated/courses.csv",
    index=False
)

print("\nCourse data exported successfully!")
print("File: data/generated/courses.csv")
print("\nFirst 5 Course Records:")
print(courses_df.head())

print("\nTotal Courses Generated:", len(courses_df))

# Convert records into a DataFrame
courses_df = pd.DataFrame(courses)

# Export course records to CSV
courses_df.to_csv(
    "data/generated/courses.csv",
    index=False
)

print("\nFirst 5 Course Records:")
print(courses_df.head())

print("\nTotal Courses Generated:", len(courses_df))
print("Course data exported successfully!")
print("File: data/generated/courses.csv")

# Generate enrollment records
enrollments = []

# Create all possible student-course combinations
combinations = [
    (student_id, course_id)
    for student_id in students_df["student_id"]
    for course_id in courses_df["course_id"]
]

# Randomly select 400 unique combinations
selected_combinations = random.sample(
    combinations,
    NUM_ENROLLMENTS
)

for student_id, course_id in selected_combinations:

    enrollment_date = date(2026, 8, 1) + timedelta(
        days=random.randint(0, 45)
    )

    enrollment = {
        "enrollment_id": f"ENR-{student_id}-{course_id}",
        "student_id": student_id,
        "course_id": course_id,
        "term": "2026-FALL",
        "enrollment_date": enrollment_date,
        "end_date": None,
        "status": "active"
    }

    enrollments.append(enrollment)

# Convert to DataFrame
enrollments_df = pd.DataFrame(enrollments)

# Export enrollment records
enrollments_df.to_csv(
    "data/generated/enrollments.csv",
    index=False
)

print("\nFirst 5 Enrollment Records:")
print(enrollments_df.head())

print("\nTotal Enrollments Generated:", len(enrollments_df))
print("Enrollment data exported successfully!")
print("File: data/generated/enrollments.csv")


# Generate attendance records
attendance_records = []

for _, enrollment in enrollments_df.iterrows():

    enrollment_id = enrollment["enrollment_id"]

    enrollment_date = pd.to_datetime(
        enrollment["enrollment_date"]
    ).date()

    # Generate weekly attendance events within the academic year
    for week in range(52):

        attendance_date = enrollment_date + timedelta(
            days=7 * week
        )

        # Stop after the academic year
        if attendance_date > date(2027, 7, 31):
            break

        attendance_status = random.choices(
            ["present", "absent", "approved_absence"],
            weights=[75, 15, 10]
        )[0]

        attendance = {
            "attendance_id": (
                f"ATT-{enrollment_id}-{attendance_date}"
            ),
            "enrollment_id": enrollment_id,
            "attendance_date": attendance_date,
            "attendance_status": attendance_status,
            "recorded_at": datetime.combine(
                attendance_date,
                datetime.min.time()
            )
        }

        attendance_records.append(attendance)

attendance_df = pd.DataFrame(attendance_records)

attendance_df.to_csv(
    "data/generated/attendance_events.csv",
    index=False
)

print("\nTotal Attendance Records:", len(attendance_df))
print("Attendance data exported successfully!")

# Generate assessment records
assessments = []

assessment_dates = [
    date(2026, 10, 1),
    date(2026, 10, 20),
    date(2026, 11, 10)
]

assessment_types = ["quiz", "assignment", "exam"]

for _, course in courses_df.iterrows():

    course_id = course["course_id"]

    for i, assessment_date in enumerate(assessment_dates):

        assessment = {
            "assessment_id": f"ASM-{course_id}-{i + 1:02d}",
            "course_id": course_id,
            "assessment_name": f"Assessment {i + 1}",
            "assessment_type": random.choice(assessment_types),
            "total_marks": 100.0,
            "assessment_date": assessment_date,
            "status": "completed"
        }

        assessments.append(assessment)

assessments_df = pd.DataFrame(assessments)

assessments_df.to_csv(
    "data/generated/assessments.csv",
    index=False
)

print("\nTotal Assessments Generated:", len(assessments_df))
print("Assessment data exported successfully!")

# Generate assessment result records
assessment_results = []

result_number = 1

for _, enrollment in enrollments_df.iterrows():

    enrollment_id = enrollment["enrollment_id"]
    course_id = enrollment["course_id"]

    # Find assessments belonging to this enrollment's course
    course_assessments = assessments_df[
        assessments_df["course_id"] == course_id
    ]

    for _, assessment in course_assessments.iterrows():

        result_status = random.choices(
            ["submitted", "missed", "pending"],
            weights=[80, 10, 10]
        )[0]

        marks_obtained = None
        submitted_at = None

        if result_status == "submitted":

            marks_obtained = round(
                random.uniform(35, 100), 2
            )

            submitted_at = datetime.combine(
                assessment["assessment_date"],
                datetime.min.time()
            )

        result = {
            "result_id": f"RES-{result_number:06d}",
            "assessment_id": assessment["assessment_id"],
            "enrollment_id": enrollment_id,
            "marks_obtained": marks_obtained,
            "result_status": result_status,
            "submitted_at": submitted_at
        }

        assessment_results.append(result)
        result_number += 1

assessment_results_df = pd.DataFrame(assessment_results)

assessment_results_df.to_csv(
    "data/generated/assessment_results.csv",
    index=False
)

print("\nTotal Assessment Results Generated:",
      len(assessment_results_df))

print("Assessment result data exported successfully!")

# Generate LMS activity records
lms_activities = []

activity_types = [
    "login",
    "video_watched",
    "resource_downloaded",
    "assignment_viewed",
    "forum_post"
]

activity_number = 1

for _, enrollment in enrollments_df.iterrows():

    student_id = enrollment["student_id"]
    enrollment_id = enrollment["enrollment_id"]
    enrollment_date = pd.to_datetime(
        enrollment["enrollment_date"]
    ).date()

    # Generate 5 activities for each enrollment
    for i in range(5):

        activity_date = enrollment_date + timedelta(
            days=random.randint(0, 59)
        )

        activity_type = random.choice(activity_types)

        activity = {
            "activity_id": f"LMS-{activity_number:06d}",
            "student_id": student_id,
            "enrollment_id": enrollment_id,
            "activity_type": activity_type,
            "activity_value": round(random.uniform(1, 100), 2),
            "activity_timestamp": datetime.combine(
                activity_date,
                datetime.min.time()
            ),
            "duration_minutes": round(
                random.uniform(1, 90), 2
            )
        }

        lms_activities.append(activity)
        activity_number += 1

# Convert to DataFrame
lms_activities_df = pd.DataFrame(lms_activities)

# Export LMS activities
lms_activities_df.to_csv(
    "data/generated/lms_activities.csv",
    index=False
)

print("\nFirst 5 LMS Activity Records:")
print(lms_activities_df.head())

print("\nTotal LMS Activities Generated:",
      len(lms_activities_df))

print("LMS activity data exported successfully!")


# Generate support cases
support_cases = []

case_types = [
    "academic",
    "financial",
    "technical",
    "personal",
    "attendance"
]

priorities = ["low", "medium", "high"]

case_statuses = [
    "open",
    "in_progress",
    "resolved",
    "closed"
]

case_number = 1

for _, student in students_df.iterrows():

    student_id = student["student_id"]

    number_of_cases = random.randint(0, 2)

    for i in range(number_of_cases):

        opened_date = date(2026, 8, 1) + timedelta(
            days=random.randint(0, 100)
        )

        case_status = random.choice(case_statuses)

        # Select the case type only once
        case_type = random.choice(case_types)

        closed_date = None

        if case_status in ["resolved", "closed"]:
            closed_date = opened_date + timedelta(
                days=random.randint(1, 20)
            )

        support_case = {
            "case_id": f"SUP-{case_number:06d}",
            "student_id": student_id,
            "case_type": case_type,
            "description": f"Student raised a {case_type} support request",
            "priority": random.choice(priorities),
            "status": case_status,
            "opened_at": datetime.combine(
                opened_date,
                datetime.min.time()
            ),
            "closed_at": (
                datetime.combine(closed_date, datetime.min.time())
                if closed_date else None
            )
        }

        support_cases.append(support_case)
        case_number += 1

support_cases_df = pd.DataFrame(support_cases)

support_cases_df.to_csv(
    "data/generated/support_cases.csv",
    index=False
)

print("\nFirst 5 Support Case Records:")
print(support_cases_df.head())

print("\nTotal Support Cases Generated:",
      len(support_cases_df))

print("Support case data exported successfully!")



# Generate intervention records
interventions = []

intervention_types = [
    "academic_counselling",
    "mentoring",
    "attendance_followup",
    "financial_assistance",
    "learning_support"
]

intervention_statuses = [
    "planned",
    "in_progress",
    "completed",
    "cancelled"
]

intervention_number = 1

for _, student in students_df.iterrows():

    student_id = student["student_id"]

    # Generate 0, 1, or 2 interventions per student
    number_of_interventions = random.randint(0, 2)

    # Find support cases belonging to this student
    student_cases = support_cases_df[
        support_cases_df["student_id"] == student_id
    ]

    for i in range(number_of_interventions):

        trigger_date = date(2026, 9, 1) + timedelta(
            days=random.randint(0, 60)
        )

        intervention_status = random.choice(
            intervention_statuses
        )

        start_date = None
        end_date = None

        if intervention_status in [
            "in_progress",
            "completed"
        ]:
            start_date = trigger_date + timedelta(days=1)

        if intervention_status == "completed":
            end_date = start_date + timedelta(
                days=random.randint(7, 30)
            )

        # Link to a support case when one is available
        if len(student_cases) > 0 and random.choice([True, False]):
            case_id = random.choice(
                student_cases["case_id"].tolist()
            )
        else:
            case_id = None

        intervention = {
            "intervention_id": f"INT-2026-{intervention_number:06d}",
            "student_id": student_id,
            "case_id": case_id,
            "intervention_type": random.choice(
                intervention_types
            ),
            "description": "Student support intervention",
            "status": intervention_status,
            "trigger_date": trigger_date,
            "start_date": start_date,
            "end_date": end_date
        }

        interventions.append(intervention)
        intervention_number += 1

interventions_df = pd.DataFrame(interventions)

interventions_df.to_csv(
    "data/generated/interventions.csv",
    index=False
)

print("\nFirst 5 Intervention Records:")
print(interventions_df.head())

print("\nTotal Interventions Generated:",
      len(interventions_df))

print("Intervention data exported successfully!")



# Generate outcome records
outcomes = []

outcome_types = [
    "attendance_improved",
    "performance_improved",
    "course_completed",
    "no_improvement",
    "student_withdrawn"
]

outcome_number = 1

for _, intervention in interventions_df.iterrows():

    # Generate outcomes only for completed interventions
    if intervention["status"] != "completed":
        continue

    # Generate an outcome for 70% of completed interventions
    if random.random() > 0.70:
        continue

    intervention_id = intervention["intervention_id"]
    student_id = intervention["student_id"]

    recorded_date = intervention["end_date"]

    outcome = {
        "outcome_id": f"OUT-{outcome_number:06d}",
        "student_id": student_id,
        "intervention_id": intervention_id,
        "outcome_type": random.choice(outcome_types),
        "description": "Student progress evaluation",
        "recorded_at": datetime.combine(
            recorded_date,
            datetime.min.time()
        ),
        "evaluation_date": recorded_date
    }

    outcomes.append(outcome)
    outcome_number += 1

outcomes_df = pd.DataFrame(outcomes)

outcomes_df.to_csv(
    "data/generated/outcomes.csv",
    index=False
)

print("\nFirst 5 Outcome Records:")
print(outcomes_df.head())

print("\nTotal Outcomes Generated:", len(outcomes_df))

print("Outcome data exported successfully!")

