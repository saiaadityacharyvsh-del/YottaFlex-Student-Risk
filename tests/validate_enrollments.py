
import pandas as pd

# Load the required CSV files
students_df = pd.read_csv("data/generated/students.csv")
courses_df = pd.read_csv("data/generated/courses.csv")
enrollments_df = pd.read_csv("data/generated/enrollments.csv")

# Collect valid IDs
student_ids = set(students_df["student_id"])
course_ids = set(courses_df["course_id"])

# Check 1: Duplicate primary keys
duplicate_student_ids = students_df["student_id"].duplicated().sum()
duplicate_course_ids = courses_df["course_id"].duplicated().sum()
duplicate_enrollment_ids = enrollments_df["enrollment_id"].duplicated().sum()

# Check 2: Enrollment must reference an existing student
invalid_student_refs = enrollments_df[
    ~enrollments_df["student_id"].isin(student_ids)
]

# Check 3: Enrollment must reference an existing course
invalid_course_refs = enrollments_df[
    ~enrollments_df["course_id"].isin(course_ids)
]

# Check 4: Enrollment ID must follow the required format
invalid_enrollment_ids = enrollments_df[
    enrollments_df.apply(
        lambda row: row["enrollment_id"] != (
            f"ENR-{row['student_id']}-{row['course_id']}"
        ),
        axis=1
    )
]

# Check 5: A student cannot have duplicate enrollment
# in the same course during the same term
duplicate_enrollments = enrollments_df.duplicated(
    subset=["student_id", "course_id", "term"]
).sum()

print("\n========== ENROLLMENT VALIDATION ==========")

print("Duplicate Student IDs:", duplicate_student_ids)
print("Duplicate Course IDs:", duplicate_course_ids)
print("Duplicate Enrollment IDs:", duplicate_enrollment_ids)
print("Invalid Student References:", len(invalid_student_refs))
print("Invalid Course References:", len(invalid_course_refs))
print("Incorrect Enrollment ID Formats:", len(invalid_enrollment_ids))
print("Duplicate Student-Course-Term combinations:", duplicate_enrollments)

if (
    duplicate_student_ids == 0
    and duplicate_course_ids == 0
    and duplicate_enrollment_ids == 0
    and len(invalid_student_refs) == 0
    and len(invalid_course_refs) == 0
    and len(invalid_enrollment_ids) == 0
    and duplicate_enrollments == 0
):
    print("\nSUCCESS: Enrollment validation passed!")
else:
    print("\nFAILED: Enrollment validation found errors.")
