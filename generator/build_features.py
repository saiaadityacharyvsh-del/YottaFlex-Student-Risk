
import pandas as pd

# Prediction cutoff date
CUTOFF_DATE = pd.Timestamp("2026-11-01")

# Load source datasets
enrollments = pd.read_csv("data/generated/enrollments.csv")
attendance = pd.read_csv("data/generated/attendance_events.csv")
assessments = pd.read_csv("data/generated/assessments.csv")
results = pd.read_csv("data/generated/assessment_results.csv")
lms = pd.read_csv("data/generated/lms_activities.csv")

print("Source datasets loaded successfully!")

# Convert date columns
attendance["attendance_date"] = pd.to_datetime(
    attendance["attendance_date"]
)

assessments["assessment_date"] = pd.to_datetime(
    assessments["assessment_date"]
)

lms["activity_timestamp"] = pd.to_datetime(
    lms["activity_timestamp"]
)

# Keep only records available by the prediction cutoff
attendance = attendance[
    attendance["attendance_date"] <= CUTOFF_DATE
]

assessments = assessments[
    assessments["assessment_date"] <= CUTOFF_DATE
]

lms = lms[
    lms["activity_timestamp"] <= CUTOFF_DATE
]

print("\nHistorical records filtered successfully!")

print("Attendance records:", len(attendance))
print("Assessments:", len(assessments))
print("LMS activities:", len(lms))


# Calculate attendance features for each enrollment

attendance_summary = attendance.groupby("enrollment_id").agg(
    total_attendance_sessions=("attendance_status", "count"),
    present_sessions=(
        "attendance_status",
        lambda x: (x == "present").sum()
    ),
    absent_sessions=(
        "attendance_status",
        lambda x: (x == "absent").sum()
    ),
    approved_absences=(
        "attendance_status",
        lambda x: (x == "approved_absence").sum()
    )
).reset_index()

# Calculate attendance percentage.
# Approved absences are excluded from the denominator.
attendance_summary["attendance_percentage"] = (
    attendance_summary["present_sessions"]
    / (
        attendance_summary["present_sessions"]
        + attendance_summary["absent_sessions"]
    ).replace(0, pd.NA)
) * 100

print("\nAttendance feature calculation completed!")

print("\nFirst 5 attendance feature records:")
print(attendance_summary.head())

print("\nAttendance feature rows:", len(attendance_summary))


# Calculate historical assessment features

assessment_history = results.merge(
    assessments[
        ["assessment_id", "assessment_date", "total_marks"]
    ],
    on="assessment_id",
    how="inner"
)

# Calculate marks percentage only when marks are available
assessment_history["score_percentage"] = (
    assessment_history["marks_obtained"]
    / assessment_history["total_marks"]
) * 100

# Summarize assessment performance for each enrollment
assessment_summary = assessment_history.groupby(
    "enrollment_id"
).agg(
    submitted_assessments=(
        "result_status",
        lambda x: (x == "submitted").sum()
    ),
    missed_assessments=(
        "result_status",
        lambda x: (x == "missed").sum()
    ),
    pending_assessments=(
        "result_status",
        lambda x: (x == "pending").sum()
    ),
    average_assessment_percentage=(
        "score_percentage",
        "mean"
    )
).reset_index()

print("\nAssessment feature calculation completed!")

print("\nFirst 5 assessment feature records:")
print(assessment_summary.head())

print("\nAssessment feature rows:", len(assessment_summary))


# Calculate LMS engagement features

lms_summary = lms.groupby("enrollment_id").agg(
    total_lms_activities=("activity_id", "count"),
    total_lms_duration_minutes=("duration_minutes", "sum"),
    unique_activity_types=("activity_type", "nunique")
).reset_index()

print("\nLMS feature calculation completed!")

print("\nFirst 5 LMS feature records:")
print(lms_summary.head())

print("\nLMS feature rows:", len(lms_summary))


# Combine all enrollment-level features

features = attendance_summary.merge(
    assessment_summary,
    on="enrollment_id",
    how="outer"
)

features = features.merge(
    lms_summary,
    on="enrollment_id",
    how="outer"
)

# Attach student ID to each enrollment
features = features.merge(
    enrollments[["enrollment_id", "student_id"]],
    on="enrollment_id",
    how="left"
)

print("\nAll enrollment-level features combined!")

print("\nFirst 5 combined records:")
print(features.head())

print("\nCombined feature rows:", len(features))
print("\nMissing values:")
print(features.isnull().sum())


# Aggregate enrollment features into student-level features

# Calculate assessment score totals for weighted average
features["assessment_score_total"] = (
    features["average_assessment_percentage"]
    * features["submitted_assessments"]
)

student_features = features.groupby("student_id").agg(
    total_attendance_sessions=("total_attendance_sessions", "sum"),
    present_sessions=("present_sessions", "sum"),
    absent_sessions=("absent_sessions", "sum"),
    approved_absences=("approved_absences", "sum"),
    submitted_assessments=("submitted_assessments", "sum"),
    missed_assessments=("missed_assessments", "sum"),
    pending_assessments=("pending_assessments", "sum"),
    assessment_score_total=("assessment_score_total", "sum"),
    total_lms_activities=("total_lms_activities", "sum"),
    total_lms_duration_minutes=("total_lms_duration_minutes", "sum"),
    unique_activity_types=("unique_activity_types", "sum")
).reset_index()

# Calculate student-level attendance percentage
attendance_denominator = (
    student_features["present_sessions"]
    + student_features["absent_sessions"]
)

student_features["attendance_percentage"] = (
    student_features["present_sessions"]
    / attendance_denominator.replace(0, pd.NA)
) * 100

# Calculate weighted assessment average
student_features["average_assessment_percentage"] = (
    student_features["assessment_score_total"]
    / student_features["submitted_assessments"].replace(0, pd.NA)
)

# Remove the temporary calculation column
student_features.drop(
    columns=["assessment_score_total"],
    inplace=True
)

# Include students who have no enrollments or feature records
students = pd.read_csv("data/generated/students.csv")

student_features = students[["student_id"]].merge(
    student_features,
    on="student_id",
    how="left"
)

# Fill missing event counts with zero, but preserve missing averages
count_columns = [
    "total_attendance_sessions",
    "present_sessions",
    "absent_sessions",
    "approved_absences",
    "submitted_assessments",
    "missed_assessments",
    "pending_assessments",
    "total_lms_activities",
    "total_lms_duration_minutes",
    "unique_activity_types"
]

student_features[count_columns] = (
    student_features[count_columns].fillna(0)
)

print("\nStudent-level feature aggregation completed!")

print("\nFirst 5 student feature records:")
print(student_features.head())

print("\nTotal student feature rows:", len(student_features))
print("\nMissing values:")
print(student_features.isnull().sum())


# Add indicators for missing historical information

student_features["attendance_data_missing"] = (
    student_features["attendance_percentage"].isna().astype(int)
)

student_features["assessment_data_missing"] = (
    student_features["average_assessment_percentage"].isna().astype(int)
)

# Export final student-level feature dataset
student_features.to_csv(
    "data/generated/student_risk_features.csv",
    index=False
)

print("\nStudent risk features exported successfully!")
print("File: data/generated/student_risk_features.csv")

print("\nFinal dataset shape:", student_features.shape)
print("Unique students:", student_features["student_id"].nunique())

print("\nMissing data indicators:")
print(
    student_features[
        ["attendance_data_missing", "assessment_data_missing"]
    ].sum()
)


# Generate separate future-outcome ground truth labels

# Load future assessment results
all_results = pd.read_csv(
    "data/generated/assessment_results.csv"
)

all_assessments = pd.read_csv(
    "data/generated/assessments.csv"
)

# Find assessments scheduled after the prediction cutoff
future_assessments = all_assessments[
    pd.to_datetime(all_assessments["assessment_date"])
    == pd.Timestamp("2026-11-10")
]

# Join future results with their assessment dates
future_results = all_results.merge(
    future_assessments[["assessment_id", "assessment_date"]],
    on="assessment_id",
    how="inner"
)

# Attach student IDs
future_results = future_results.merge(
    enrollments[["enrollment_id", "student_id"]],
    on="enrollment_id",
    how="left"
)

# Identify future risk conditions
future_results["low_score"] = (
    (future_results["result_status"] == "submitted")
    & (future_results["marks_obtained"] < 50)
)

future_results["missed_assessment"] = (
    future_results["result_status"] == "missed"
)

# Only submitted or missed assessments provide an evaluated outcome
future_results["evaluated"] = future_results["result_status"].isin(
    ["submitted", "missed"]
)

# Aggregate future outcomes by student
ground_truth = future_results.groupby("student_id").agg(
    has_evaluated_result=("evaluated", "any"),
    has_low_score=("low_score", "any"),
    has_missed_assessment=("missed_assessment", "any")
).reset_index()


# Include every student, even those without future assessment records
all_students = pd.read_csv("data/generated/students.csv")

ground_truth = all_students[["student_id"]].merge(
    ground_truth,
    on="student_id",
    how="left"
)

# Students without future records remain unlabelled
ground_truth["has_evaluated_result"] = (
    ground_truth["has_evaluated_result"].fillna(False)
)

ground_truth["has_low_score"] = (
    ground_truth["has_low_score"].fillna(False)
)

ground_truth["has_missed_assessment"] = (
    ground_truth["has_missed_assessment"].fillna(False)
)


# Assign labels only where an evaluated result exists
ground_truth["at_risk"] = pd.NA

evaluated_mask = ground_truth["has_evaluated_result"]

ground_truth.loc[evaluated_mask, "at_risk"] = (
    ground_truth.loc[evaluated_mask, "has_low_score"]
    | ground_truth.loc[evaluated_mask, "has_missed_assessment"]
).astype(int)

# Explain the label
ground_truth["label_reason"] = "no_evaluated_result"

ground_truth.loc[
    ground_truth["has_low_score"],
    "label_reason"
] = "future_score_below_50"

ground_truth.loc[
    ground_truth["has_missed_assessment"],
    "label_reason"
] = "future_assessment_missed"

ground_truth.loc[
    ground_truth["has_low_score"]
    & ground_truth["has_missed_assessment"],
    "label_reason"
] = "future_low_score_and_missed_assessment"

ground_truth.loc[
    evaluated_mask
    & ~ground_truth["has_low_score"]
    & ~ground_truth["has_missed_assessment"],
    "label_reason"
] = "no_future_risk_condition"

ground_truth["target_date"] = "2026-11-10"

# Export ground truth separately from model features
ground_truth.to_csv(
    "data/generated/ground_truth.csv",
    index=False
)

print("\nGround truth generated successfully!")
print("Total labelled students:", evaluated_mask.sum())
print("At-risk students:", ground_truth["at_risk"].eq(1).sum())
print("Not-at-risk students:", ground_truth["at_risk"].eq(0).sum())
print("Unlabelled students:", ground_truth["at_risk"].isna().sum())

print("\nGround truth preview:")
print(ground_truth.head())

print("\nGround truth file:")
print("data/generated/ground_truth.csv")





