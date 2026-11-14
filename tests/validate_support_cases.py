

import pandas as pd

# ==========================================
# LOAD CSV FILES
# ==========================================

students_df = pd.read_csv("data/generated/students.csv")
cases_df = pd.read_csv("data/generated/support_cases.csv")

# ==========================================
# CHECK REQUIRED COLUMNS
# ==========================================

required_columns = [
    "case_id",
    "student_id",
    "case_type",
    "priority",
    "status",
    "opened_at",
    "closed_at"
]

missing_columns = [
    column for column in required_columns
    if column not in cases_df.columns
]

if missing_columns:
    print("\nERROR: Missing columns:", missing_columns)
    raise SystemExit

# ==========================================
# CHECK 1: DUPLICATE CASE IDs
# ==========================================

duplicate_ids = cases_df["case_id"].duplicated().sum()

# ==========================================
# CHECK 2: INVALID STUDENT REFERENCES
# ==========================================

student_ids = set(students_df["student_id"])

invalid_student_refs = cases_df[
    ~cases_df["student_id"].isin(student_ids)
]

# ==========================================
# CHECK 3: ALLOWED CASE TYPES
# ==========================================

allowed_case_types = [
    "academic",
    "financial",
    "technical",
    "personal",
    "attendance"
]

invalid_case_types = cases_df[
    ~cases_df["case_type"].isin(allowed_case_types)
]

# ==========================================
# CHECK 4: ALLOWED PRIORITIES
# ==========================================

allowed_priorities = ["low", "medium", "high"]

invalid_priorities = cases_df[
    ~cases_df["priority"].isin(allowed_priorities)
]

# ==========================================
# CHECK 5: ALLOWED STATUSES
# ==========================================

allowed_statuses = [
    "open",
    "in_progress",
    "resolved",
    "closed"
]

invalid_statuses = cases_df[
    ~cases_df["status"].isin(allowed_statuses)
]

# ==========================================
# CONVERT DATE COLUMNS
# ==========================================

cases_df["opened_at"] = pd.to_datetime(
    cases_df["opened_at"],
    errors="coerce"
)

cases_df["closed_at"] = pd.to_datetime(
    cases_df["closed_at"],
    errors="coerce"
)

# ==========================================
# CHECK 6: VALID OPENING DATES
# ==========================================

invalid_opening_dates = cases_df[
    cases_df["opened_at"].isna()
]

# ==========================================
# CHECK 7: CLOSING DATE CANNOT BE BEFORE
# OPENING DATE
# ==========================================

invalid_closing_dates = cases_df[
    cases_df["closed_at"].notna()
    & (cases_df["closed_at"] < cases_df["opened_at"])
]

# ==========================================
# CHECK 8: OPEN / IN-PROGRESS CASES
# MUST NOT HAVE CLOSING DATES
# ==========================================

active_cases_with_closing_date = cases_df[
    cases_df["status"].isin(["open", "in_progress"])
    & cases_df["closed_at"].notna()
]

# ==========================================
# CHECK 9: RESOLVED / CLOSED CASES
# MUST HAVE CLOSING DATES
# ==========================================

completed_cases_without_closing_date = cases_df[
    cases_df["status"].isin(["resolved", "closed"])
    & cases_df["closed_at"].isna()
]

# ==========================================
# DISPLAY RESULTS
# ==========================================

print("\n========== SUPPORT CASE VALIDATION ==========")

print("Total Support Cases:", len(cases_df))
print("Duplicate Case IDs:", duplicate_ids)
print("Invalid Student References:", len(invalid_student_refs))
print("Invalid Case Types:", len(invalid_case_types))
print("Invalid Priorities:", len(invalid_priorities))
print("Invalid Statuses:", len(invalid_statuses))
print("Invalid Opening Dates:", len(invalid_opening_dates))
print("Invalid Closing Dates:", len(invalid_closing_dates))
print("Active Cases With Closing Dates:", len(active_cases_with_closing_date))
print(
    "Completed Cases Without Closing Dates:",
    len(completed_cases_without_closing_date)
)

# ==========================================
# FINAL RESULT
# ==========================================

if (
    duplicate_ids == 0
    and len(invalid_student_refs) == 0
    and len(invalid_case_types) == 0
    and len(invalid_priorities) == 0
    and len(invalid_statuses) == 0
    and len(invalid_opening_dates) == 0
    and len(invalid_closing_dates) == 0
    and len(active_cases_with_closing_date) == 0
    and len(completed_cases_without_closing_date) == 0
):
    print("\nSUCCESS: Support Case validation passed!")
else:
    print("\nFAILED: Support Case validation found errors.")
