
import pandas as pd
import re

# ==========================================
# LOAD CSV FILES
# ==========================================

courses_df = pd.read_csv("data/generated/courses.csv")
assessments_df = pd.read_csv("data/generated/assessments.csv")

# ==========================================
# CHECK 1: DUPLICATE ASSESSMENT IDs
# ==========================================

duplicate_ids = assessments_df["assessment_id"].duplicated().sum()

# ==========================================
# CHECK 2: INVALID COURSE REFERENCES
# ==========================================

course_ids = set(courses_df["course_id"])

invalid_course_refs = assessments_df[
    ~assessments_df["course_id"].isin(course_ids)
]

# ==========================================
# CHECK 3: ASSESSMENT ID FORMAT
# Expected: ASM-CRS-000001-01
# ==========================================

def validate_assessment_id(row):
    expected_pattern = (
        rf"ASM-{re.escape(str(row['course_id']))}-\d{{2}}"
    )

    return bool(
        re.fullmatch(expected_pattern, str(row["assessment_id"]))
    )


incorrect_ids = assessments_df[
    ~assessments_df.apply(validate_assessment_id, axis=1)
]

# ==========================================
# CHECK 4: ALLOWED ASSESSMENT TYPES
# ==========================================

allowed_types = [
    "quiz",
    "assignment",
    "exam"
]

invalid_types = assessments_df[
    ~assessments_df["assessment_type"].isin(allowed_types)
]

# ==========================================
# CHECK 5: TOTAL MARKS MUST BE POSITIVE
# ==========================================

assessments_df["total_marks"] = pd.to_numeric(
    assessments_df["total_marks"],
    errors="coerce"
)

invalid_marks = assessments_df[
    assessments_df["total_marks"].isna()
    | (assessments_df["total_marks"] <= 0)
]

# ==========================================
# CHECK 6: DUPLICATE ASSESSMENTS
# FOR THE SAME COURSE AND SEQUENCE
# ==========================================

assessment_sequences = assessments_df["assessment_id"].str.extract(
    r"-(\d{2})$"
)

assessments_df["assessment_sequence"] = assessment_sequences[0]

duplicate_course_assessments = assessments_df.duplicated(
    subset=["course_id", "assessment_sequence"]
).sum()

# ==========================================
# DISPLAY RESULTS
# ==========================================

print("\n========== ASSESSMENT VALIDATION ==========")

print("Total Assessments:", len(assessments_df))
print("Duplicate Assessment IDs:", duplicate_ids)
print("Invalid Course References:", len(invalid_course_refs))
print("Incorrect Assessment ID Formats:", len(incorrect_ids))
print("Invalid Assessment Types:", len(invalid_types))
print("Invalid Total Marks:", len(invalid_marks))
print(
    "Duplicate Course-Assessment Numbers:",
    duplicate_course_assessments
)

# ==========================================
# FINAL RESULT
# ==========================================

if (
    duplicate_ids == 0
    and len(invalid_course_refs) == 0
    and len(incorrect_ids) == 0
    and len(invalid_types) == 0
    and len(invalid_marks) == 0
    and duplicate_course_assessments == 0
):
    print("\nSUCCESS: Assessment validation passed!")
else:
    print("\nFAILED: Assessment validation found errors.")

