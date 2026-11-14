
import pandas as pd

# ==========================================
# LOAD CSV FILES
# ==========================================

students_df = pd.read_csv("data/generated/students.csv")
cases_df = pd.read_csv("data/generated/support_cases.csv")
interventions_df = pd.read_csv("data/generated/interventions.csv")

# ==========================================
# CHECK REQUIRED COLUMNS
# ==========================================

required_columns = [
    "intervention_id",
    "student_id",
    "case_id",
    "intervention_type",
    "status",
    "trigger_date",
    "start_date",
    "end_date"
]

missing_columns = [
    column for column in required_columns
    if column not in interventions_df.columns
]

if missing_columns:
    print("\nERROR: Missing columns:", missing_columns)
    print("Actual columns:", interventions_df.columns.tolist())
    raise SystemExit

# ==========================================
# CONVERT DATE COLUMNS
# ==========================================

for column in ["trigger_date", "start_date", "end_date"]:
    interventions_df[column] = pd.to_datetime(
        interventions_df[column],
        errors="coerce"
    )

# ==========================================
# CHECK 1: DUPLICATE INTERVENTION IDs
# ==========================================

duplicate_ids = interventions_df[
    "intervention_id"
].duplicated().sum()

# ==========================================
# CHECK 2: INVALID STUDENT REFERENCES
# ==========================================

student_ids = set(students_df["student_id"])

invalid_student_refs = interventions_df[
    ~interventions_df["student_id"].isin(student_ids)
]

# ==========================================
# CHECK 3: INVALID CASE REFERENCES
# CASE ID IS OPTIONAL
# ==========================================

case_ids = set(cases_df["case_id"])

invalid_case_refs = interventions_df[
    interventions_df["case_id"].notna()
    & ~interventions_df["case_id"].isin(case_ids)
]

# ==========================================
# CHECK 4: LINKED CASE MUST BELONG TO
# THE SAME STUDENT
# ==========================================

case_student_map = cases_df.set_index("case_id")["student_id"]

linked_case_students = interventions_df["case_id"].map(
    case_student_map
)

case_student_mismatches = interventions_df[
    interventions_df["case_id"].notna()
    & (
        interventions_df["student_id"]
        != linked_case_students
    )
]

# ==========================================
# CHECK 5: ALLOWED INTERVENTION TYPES
# ==========================================

allowed_types = [
    "academic_counselling",
    "mentoring",
    "attendance_followup",
    "financial_assistance",
    "learning_support"
]

invalid_types = interventions_df[
    ~interventions_df["intervention_type"].isin(allowed_types)
]

# ==========================================
# CHECK 6: ALLOWED INTERVENTION STATUSES
# ==========================================

allowed_statuses = [
    "planned",
    "in_progress",
    "completed",
    "cancelled"
]

invalid_statuses = interventions_df[
    ~interventions_df["status"].isin(allowed_statuses)
]

# ==========================================
# CHECK 7: VALID TRIGGER DATES
# ==========================================

invalid_trigger_dates = interventions_df[
    interventions_df["trigger_date"].isna()
]

# ==========================================
# CHECK 8: START DATE CANNOT BE BEFORE
# TRIGGER DATE
# ==========================================

invalid_start_dates = interventions_df[
    interventions_df["start_date"].notna()
    & (
        interventions_df["start_date"]
        < interventions_df["trigger_date"]
    )
]

# ==========================================
# CHECK 9: END DATE CANNOT BE BEFORE
# START DATE
# ==========================================

invalid_end_dates = interventions_df[
    interventions_df["end_date"].notna()
    & (
        interventions_df["start_date"].isna()
        | (
            interventions_df["end_date"]
            < interventions_df["start_date"]
        )
    )
]

# ==========================================
# CHECK 10: COMPLETED INTERVENTIONS MUST
# HAVE START AND END DATES
# ==========================================

completed_without_dates = interventions_df[
    (interventions_df["status"] == "completed")
    & (
        interventions_df["start_date"].isna()
        | interventions_df["end_date"].isna()
    )
]

# ==========================================
# CHECK 11: NON-COMPLETED INTERVENTIONS
# MUST NOT HAVE END DATES
# ==========================================

non_completed_with_end_date = interventions_df[
    (interventions_df["status"] != "completed")
    & interventions_df["end_date"].notna()
]

# ==========================================
# DISPLAY RESULTS
# ==========================================

print("\n========== INTERVENTION VALIDATION ==========")

print("Total Interventions:", len(interventions_df))
print("Duplicate Intervention IDs:", duplicate_ids)
print("Invalid Student References:", len(invalid_student_refs))
print("Invalid Case References:", len(invalid_case_refs))
print("Case-Student Mismatches:", len(case_student_mismatches))
print("Invalid Intervention Types:", len(invalid_types))
print("Invalid Statuses:", len(invalid_statuses))
print("Invalid Trigger Dates:", len(invalid_trigger_dates))
print("Invalid Start Dates:", len(invalid_start_dates))
print("Invalid End Dates:", len(invalid_end_dates))
print("Completed Interventions Without Dates:", len(completed_without_dates))
print("Non-completed Interventions With End Dates:", len(non_completed_with_end_date))

# ==========================================
# FINAL RESULT
# ==========================================

if (
    duplicate_ids == 0
    and len(invalid_student_refs) == 0
    and len(invalid_case_refs) == 0
    and len(case_student_mismatches) == 0
    and len(invalid_types) == 0
    and len(invalid_statuses) == 0
    and len(invalid_trigger_dates) == 0
    and len(invalid_start_dates) == 0
    and len(invalid_end_dates) == 0
    and len(completed_without_dates) == 0
    and len(non_completed_with_end_date) == 0
):
    print("\nSUCCESS: Intervention validation passed!")
else:
    print("\nFAILED: Intervention validation found errors.")
