
import pandas as pd

# ==========================================
# LOAD CSV FILES
# ==========================================

students_df = pd.read_csv("data/generated/students.csv")
enrollments_df = pd.read_csv("data/generated/enrollments.csv")
activities_df = pd.read_csv("data/generated/lms_activities.csv")

print("\nLMS Activity Columns:")
print(activities_df.columns.tolist())

# ==========================================
# IDENTIFY COLUMN NAMES
# ==========================================

def find_column(possible_names):
    for name in possible_names:
        if name in activities_df.columns:
            return name
    return None


activity_id_col = find_column([
    "activity_id",
    "lms_activity_id"
])

timestamp_col = find_column([
    "activity_timestamp",
    "timestamp",
    "activity_date"
])

required_columns = [
    "student_id",
    "enrollment_id",
    "activity_type",
    "duration_minutes"
]

missing_columns = [
    column for column in required_columns
    if column not in activities_df.columns
]

if activity_id_col is None:
    missing_columns.append("activity_id / lms_activity_id")

if timestamp_col is None:
    missing_columns.append(
        "activity_timestamp / timestamp / activity_date"
    )

if missing_columns:
    print("\nERROR: Required columns are missing:")
    print(missing_columns)
    print("\nPlease check your LMS activity CSV.")
    raise SystemExit

# ==========================================
# CHECK 1: DUPLICATE ACTIVITY IDs
# ==========================================

duplicate_ids = activities_df[activity_id_col].duplicated().sum()

# ==========================================
# CHECK 2: INVALID STUDENT REFERENCES
# ==========================================

student_ids = set(students_df["student_id"])

invalid_student_refs = activities_df[
    ~activities_df["student_id"].isin(student_ids)
]

# ==========================================
# CHECK 3: INVALID ENROLLMENT REFERENCES
# ==========================================

enrollment_ids = set(enrollments_df["enrollment_id"])

invalid_enrollment_refs = activities_df[
    ~activities_df["enrollment_id"].isin(enrollment_ids)
]

# ==========================================
# CHECK 4: STUDENT MUST MATCH ENROLLMENT
# ==========================================

activity_check = activities_df.merge(
    enrollments_df[["enrollment_id", "student_id"]],
    on="enrollment_id",
    how="left",
    suffixes=("_activity", "_enrollment")
)

student_mismatches = activity_check[
    activity_check["student_id_activity"]
    != activity_check["student_id_enrollment"]
]

# ==========================================
# CHECK 5: ALLOWED ACTIVITY TYPES
# ==========================================

allowed_activity_types = [
    "login",
    "video_watched",
    "resource_downloaded",
    "assignment_viewed",
    "forum_post"
]

invalid_activity_types = activities_df[
    ~activities_df["activity_type"].isin(
        allowed_activity_types
    )
]

# ==========================================
# CHECK 6: VALID DURATION
# ==========================================

activities_df["duration_minutes"] = pd.to_numeric(
    activities_df["duration_minutes"],
    errors="coerce"
)

invalid_durations = activities_df[
    activities_df["duration_minutes"].isna()
    | (activities_df["duration_minutes"] < 0)
]

# ==========================================
# CHECK 7: ACTIVITY CANNOT OCCUR BEFORE
# ENROLLMENT DATE
# ==========================================

activity_check = activity_check.merge(
    enrollments_df[["enrollment_id", "enrollment_date"]],
    on="enrollment_id",
    how="left"
)

activity_check[timestamp_col] = pd.to_datetime(
    activity_check[timestamp_col],
    errors="coerce"
)

activity_check["enrollment_date"] = pd.to_datetime(
    activity_check["enrollment_date"],
    errors="coerce"
)

invalid_timestamps = activity_check[
    activity_check[timestamp_col].isna()
    | activity_check["enrollment_date"].isna()
]

activities_before_enrollment = activity_check[
    activity_check[timestamp_col]
    < activity_check["enrollment_date"]
]

# ==========================================
# DISPLAY VALIDATION RESULTS
# ==========================================

print("\n========== LMS ACTIVITY VALIDATION ==========")

print("Total LMS Activities:", len(activities_df))
print("Duplicate Activity IDs:", duplicate_ids)
print("Invalid Student References:", len(invalid_student_refs))
print("Invalid Enrollment References:", len(invalid_enrollment_refs))
print("Student-Enrollment Mismatches:", len(student_mismatches))
print("Invalid Activity Types:", len(invalid_activity_types))
print("Invalid Durations:", len(invalid_durations))
print("Invalid Timestamps:", len(invalid_timestamps))
print("Activities Before Enrollment:", len(activities_before_enrollment))

# ==========================================
# FINAL RESULT
# ==========================================

if (
    duplicate_ids == 0
    and len(invalid_student_refs) == 0
    and len(invalid_enrollment_refs) == 0
    and len(student_mismatches) == 0
    and len(invalid_activity_types) == 0
    and len(invalid_durations) == 0
    and len(invalid_timestamps) == 0
    and len(activities_before_enrollment) == 0
):
    print("\nSUCCESS: LMS Activity validation passed!")
else:
    print("\nFAILED: LMS Activity validation found errors.")
