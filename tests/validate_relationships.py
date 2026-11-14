
import pandas as pd

# Load generated CSV files
students_df = pd.read_csv("data/generated/students.csv")
support_cases_df = pd.read_csv("data/generated/support_cases.csv")
interventions_df = pd.read_csv("data/generated/interventions.csv")

# Collect all valid student IDs
student_ids = set(students_df["student_id"])

# Map each support case ID to its student ID
case_to_student = dict(
    zip(
        support_cases_df["case_id"],
        support_cases_df["student_id"]
    )
)

# Check 1: Support cases must reference valid students
invalid_support_students = support_cases_df[
    ~support_cases_df["student_id"].isin(student_ids)
]

# Check 2: Interventions must reference valid students
invalid_intervention_students = interventions_df[
    ~interventions_df["student_id"].isin(student_ids)
]

# Check 3: Interventions must reference valid support cases
# when a case_id is provided
linked_interventions = interventions_df[
    interventions_df["case_id"].notna()
]

invalid_case_references = linked_interventions[
    ~linked_interventions["case_id"].isin(
        case_to_student.keys()
    )
]

# Check 4: The intervention and support case
# must belong to the same student
wrong_case_owners = linked_interventions[
    linked_interventions.apply(
        lambda row: (
            row["case_id"] in case_to_student
            and case_to_student[row["case_id"]] != row["student_id"]
        ),
        axis=1
    )
]

print("\n========== RELATIONSHIP VALIDATION ==========")

print("Invalid support case student references:",
      len(invalid_support_students))

print("Invalid intervention student references:",
      len(invalid_intervention_students))

print("Invalid intervention case references:",
      len(invalid_case_references))

print("Interventions linked to another student's case:",
      len(wrong_case_owners))

if (
    len(invalid_support_students) == 0
    and len(invalid_intervention_students) == 0
    and len(invalid_case_references) == 0
    and len(wrong_case_owners) == 0
):
    print("\nSUCCESS: All relationships are valid!")
else:
    print("\nFAILED: Some relationship errors were found.")
