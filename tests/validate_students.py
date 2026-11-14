
import pandas as pd
import re

students = pd.read_csv("data/generated/students.csv")

print("\n========== STUDENT VALIDATION ==========")

# 1. Duplicate student IDs
duplicate_ids = students["student_id"].duplicated().sum()

# 2. Duplicate email addresses
duplicate_emails = students["email"].duplicated().sum()

# 3. Invalid student ID formats
invalid_ids = students[
    ~students["student_id"].astype(str).str.match(
        r"^STU-2026-\d{6}$"
    )
].shape[0]

# 4. Missing required fields
required_columns = [
    "student_id",
    "first_name",
    "last_name",
    "email",
    "status"
]

missing_values = students[required_columns].isna().sum().sum()

# 5. Invalid statuses
allowed_statuses = ["active", "withdrawn"]

invalid_statuses = (
    ~students["status"].isin(allowed_statuses)
).sum()

# 6. Invalid email formats
invalid_emails = (
    ~students["email"].astype(str).str.match(
        r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )
).sum()

print("Total Students:", len(students))
print("Duplicate Student IDs:", duplicate_ids)
print("Duplicate Emails:", duplicate_emails)
print("Invalid Student ID Formats:", invalid_ids)
print("Missing Required Values:", missing_values)
print("Invalid Student Statuses:", invalid_statuses)
print("Invalid Email Formats:", invalid_emails)

if (
    duplicate_ids == 0
    and duplicate_emails == 0
    and invalid_ids == 0
    and missing_values == 0
    and invalid_statuses == 0
    and invalid_emails == 0
):
    print("\nSUCCESS: Student validation passed!")
else:
    print("\nFAILED: Please check the errors above.")
