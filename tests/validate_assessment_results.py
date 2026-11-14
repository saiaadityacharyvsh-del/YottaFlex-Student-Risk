
import pandas as pd

# ==========================================
# LOAD CSV FILES
# ==========================================

enrollments_df = pd.read_csv("data/generated/enrollments.csv")
assessments_df = pd.read_csv("data/generated/assessments.csv")
results_df = pd.read_csv("data/generated/assessment_results.csv")

# ==========================================
# DISPLAY ACTUAL CSV COLUMNS
# ==========================================

print("\nAssessment Result Columns:")
print(results_df.columns.tolist())

print("\nFirst 5 Assessment Result Records:")
print(results_df.head().to_string())

# ==========================================
# CHECK REQUIRED COLUMNS
# ==========================================

required_columns = [
    "result_id",
    "enrollment_id",
    "assessment_id",
    "marks_obtained"
]

missing_columns = [
    column for column in required_columns
    if column not in results_df.columns
]

if missing_columns:
    print("\nERROR: Required columns are missing:")
    print(missing_columns)
    print("\nPlease check the actual CSV column names.")
    raise SystemExit

# Find the result status column
possible_status_columns = [
    "status",
    "result_status",
    "submission_status"
]

status_column = next(
    (
        column for column in possible_status_columns
        if column in results_df.columns
    ),
    None
)

if status_column is None:
    print("\nERROR: Could not find the result status column.")
    print("Expected one of:", possible_status_columns)
    raise SystemExit

# ==========================================
# CHECK 1: DUPLICATE RESULT IDs
# ==========================================

duplicate_ids = results_df["result_id"].duplicated().sum()

# ==========================================
# CHECK 2: INVALID ENROLLMENT REFERENCES
# ==========================================

enrollment_ids = set(enrollments_df["enrollment_id"])

invalid_enrollment_refs = results_df[
    ~results_df["enrollment_id"].isin(enrollment_ids)
]

# ==========================================
# CHECK 3: INVALID ASSESSMENT REFERENCES
# ==========================================

assessment_ids = set(assessments_df["assessment_id"])

invalid_assessment_refs = results_df[
    ~results_df["assessment_id"].isin(assessment_ids)
]

# ==========================================
# CHECK 4: ENROLLMENT COURSE MUST MATCH
# ASSESSMENT COURSE
# ==========================================

result_check = results_df.merge(
    enrollments_df[["enrollment_id", "course_id"]],
    on="enrollment_id",
    how="left"
)

result_check = result_check.merge(
    assessments_df[["assessment_id", "course_id"]],
    on="assessment_id",
    how="left",
    suffixes=("_enrollment", "_assessment")
)

course_mismatches = result_check[
    result_check["course_id_enrollment"]
    != result_check["course_id_assessment"]
]

# ==========================================
# CHECK 5: ALLOWED RESULT STATUSES
# ==========================================

allowed_statuses = [
    "submitted",
    "missed",
    "pending"
]

invalid_statuses = results_df[
    ~results_df[status_column].isin(allowed_statuses)
]

# ==========================================
# CHECK 6: MARKS CANNOT EXCEED TOTAL MARKS
# ==========================================

marks_check = results_df.merge(
    assessments_df[["assessment_id", "total_marks"]],
    on="assessment_id",
    how="left"
)

marks_check["marks_obtained"] = pd.to_numeric(
    marks_check["marks_obtained"],
    errors="coerce"
)

invalid_marks = marks_check[
    (marks_check[status_column] == "submitted")
    & (
        marks_check["marks_obtained"].isna()
        | (marks_check["marks_obtained"] < 0)
        | (
            marks_check["marks_obtained"]
            > marks_check["total_marks"]
        )
    )
]

# ==========================================
# CHECK 7: NON-SUBMITTED RESULTS MUST NOT
# CONTAIN MARKS
# ==========================================

non_submitted_with_marks = results_df[
    (
        results_df[status_column].isin(["missed", "pending"])
    )
    & pd.to_numeric(
        results_df["marks_obtained"],
        errors="coerce"
    ).notna()
]

# ==========================================
# CHECK 8: DUPLICATE ENROLLMENT-ASSESSMENT
# PAIRS
# ==========================================

duplicate_result_pairs = results_df.duplicated(
    subset=["enrollment_id", "assessment_id"]
).sum()

# ==========================================
# DISPLAY VALIDATION RESULTS
# ==========================================

print("\n========== ASSESSMENT RESULT VALIDATION ==========")

print("Total Results:", len(results_df))
print("Status Column Used:", status_column)
print("Duplicate Result IDs:", duplicate_ids)
print("Invalid Enrollment References:", len(invalid_enrollment_refs))
print("Invalid Assessment References:", len(invalid_assessment_refs))
print("Course Mismatches:", len(course_mismatches))
print("Invalid Result Statuses:", len(invalid_statuses))
print("Invalid Marks:", len(invalid_marks))
print("Non-submitted Results With Marks:", len(non_submitted_with_marks))
print("Duplicate Enrollment-Assessment Pairs:", duplicate_result_pairs)

# ==========================================
# FINAL RESULT
# ==========================================

if (
    duplicate_ids == 0
    and len(invalid_enrollment_refs) == 0
    and len(invalid_assessment_refs) == 0
    and len(course_mismatches) == 0
    and len(invalid_statuses) == 0
    and len(invalid_marks) == 0
    and len(non_submitted_with_marks) == 0
    and duplicate_result_pairs == 0
):
    print("\nSUCCESS: Assessment result validation passed!")
else:
    print("\nFAILED: Assessment result validation found errors.")
