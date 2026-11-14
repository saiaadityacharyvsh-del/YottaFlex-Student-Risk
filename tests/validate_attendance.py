
import pandas as pd

# Load CSV files
enrollments_df = pd.read_csv("data/generated/enrollments.csv")
attendance_df = pd.read_csv("data/generated/attendance_events.csv")

# Valid enrollment IDs
enrollment_ids = set(enrollments_df["enrollment_id"])

# Check 1: Duplicate attendance IDs
duplicate_ids = attendance_df["attendance_id"].duplicated().sum()

# Check 2: Every attendance event must reference an existing enrollment
invalid_enrollment_refs = attendance_df[
    ~attendance_df["enrollment_id"].isin(enrollment_ids)
]

# Check 3: Attendance ID format
incorrect_ids = attendance_df[
    attendance_df.apply(
        lambda row: row["attendance_id"] != (
            f"ATT-{row['enrollment_id']}-{row['attendance_date']}"
        ),
        axis=1
    )
]

# Check 4: Allowed attendance statuses
allowed_statuses = [
    "present",
    "absent",
    "approved_absence"
]

invalid_statuses = attendance_df[
    ~attendance_df["attendance_status"].isin(allowed_statuses)
]

# Check 5: Attendance date cannot be before enrollment date
attendance_dates = pd.to_datetime(attendance_df["attendance_date"])
enrollment_dates = pd.to_datetime(
    attendance_df["enrollment_id"].map(
        enrollments_df.set_index("enrollment_id")["enrollment_date"]
    )
)

attendance_before_enrollment = (
    attendance_dates < enrollment_dates
).sum()

# Check 6: No duplicate attendance event for the same enrollment and date
duplicate_events = attendance_df.duplicated(
    subset=["enrollment_id", "attendance_date"]
).sum()
# Check 7: Attendance cannot exceed the academic-year end date
academic_year_end = pd.Timestamp("2027-07-31")

attendance_after_academic_year = (
    attendance_dates > academic_year_end
).sum()

print("\n========== ATTENDANCE VALIDATION ==========")

print("Duplicate Attendance IDs:", duplicate_ids)
print("Invalid Enrollment References:", len(invalid_enrollment_refs))
print("Incorrect Attendance ID Formats:", len(incorrect_ids))
print("Invalid Attendance Statuses:", len(invalid_statuses))
print("Attendance Before Enrollment:", attendance_before_enrollment)
print("Duplicate Enrollment-Date Events:", duplicate_events)
print("Attendance After Academic Year:", attendance_after_academic_year)
if (
    duplicate_ids == 0
    and len(invalid_enrollment_refs) == 0
    and len(incorrect_ids) == 0
    and len(invalid_statuses) == 0
    and attendance_before_enrollment == 0
    and duplicate_events == 0
    and attendance_after_academic_year == 0
):
    print("\nSUCCESS: Attendance validation passed!")
else:
    print("\nFAILED: Attendance validation found errors.")

