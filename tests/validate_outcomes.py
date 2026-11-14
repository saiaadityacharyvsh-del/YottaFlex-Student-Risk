
import pandas as pd

# Load generated datasets
outcomes = pd.read_csv("data/generated/outcomes.csv")
students = pd.read_csv("data/generated/students.csv")
interventions = pd.read_csv("data/generated/interventions.csv")

print("\n========== OUTCOME VALIDATION ==========")

# 1. Duplicate outcome IDs
duplicate_ids = outcomes["outcome_id"].duplicated().sum()

# 2. Invalid student references
invalid_students = (~outcomes["student_id"].isin(students["student_id"])).sum()

# 3. Invalid intervention references
invalid_interventions = (
    ~outcomes["intervention_id"].isin(interventions["intervention_id"])
).sum()

# 4. Student-intervention mismatches
intervention_students = interventions.set_index("intervention_id")["student_id"]

expected_students = outcomes["intervention_id"].map(intervention_students)

student_mismatches = (outcomes["student_id"] != expected_students).sum()

# 5. Allowed outcome types
allowed_types = [
    "attendance_improved",
    "performance_improved",
    "course_completed",
    "no_improvement",
    "student_withdrawn"
]

invalid_types = (~outcomes["outcome_type"].isin(allowed_types)).sum()

# 6. Validate dates
outcomes["recorded_at"] = pd.to_datetime(
    outcomes["recorded_at"], errors="coerce"
)

outcomes["evaluation_date"] = pd.to_datetime(
    outcomes["evaluation_date"], errors="coerce"
)

invalid_dates = (
    outcomes["recorded_at"].isna().sum()
    + outcomes["evaluation_date"].isna().sum()
)

# 7. Outcomes should belong to completed interventions
intervention_status = interventions.set_index("intervention_id")["status"]

linked_statuses = outcomes["intervention_id"].map(intervention_status)

invalid_statuses = (linked_statuses != "completed").sum()

# 8. Evaluation date should not precede intervention end date
intervention_end_dates = interventions.set_index(
    "intervention_id"
)["end_date"]

expected_end_dates = pd.to_datetime(
    outcomes["intervention_id"].map(intervention_end_dates),
    errors="coerce"
)

evaluation_before_end = (
    outcomes["evaluation_date"] < expected_end_dates
).sum()

# Display results
print("Total Outcomes:", len(outcomes))
print("Duplicate Outcome IDs:", duplicate_ids)
print("Invalid Student References:", invalid_students)
print("Invalid Intervention References:", invalid_interventions)
print("Student-Intervention Mismatches:", student_mismatches)
print("Invalid Outcome Types:", invalid_types)
print("Invalid Dates:", invalid_dates)
print("Outcomes Linked to Non-completed Interventions:", invalid_statuses)
print("Evaluation Before Intervention End:", evaluation_before_end)

# Final result
if (
    duplicate_ids == 0
    and invalid_students == 0
    and invalid_interventions == 0
    and student_mismatches == 0
    and invalid_types == 0
    and invalid_dates == 0
    and invalid_statuses == 0
    and evaluation_before_end == 0
):
    print("\nSUCCESS: Outcome validation passed!")
else:
    print("\nFAILED: Please check the errors above.")
