
import pandas as pd

print("\n========== FEATURE VALIDATION ==========")

# Load generated datasets
features = pd.read_csv("data/generated/student_risk_features.csv")
ground_truth = pd.read_csv("data/generated/ground_truth.csv")

# Check 1: Exactly 5,000 student records
print("Total Feature Records:", len(features))
assert len(features) == 5000

# Check 2: Unique student IDs
print("Duplicate Student IDs:", features["student_id"].duplicated().sum())
assert features["student_id"].is_unique

# Check 3: No missing student IDs
print("Missing Student IDs:", features["student_id"].isna().sum())
assert features["student_id"].notna().all()

# Check 4: No future target information in features
future_columns = [
    "at_risk",
    "label_reason",
    "has_low_score",
    "has_missed_assessment"
]

leaked_columns = [
    column for column in future_columns
    if column in features.columns
]

print("Future Label Columns in Features:", leaked_columns)
assert len(leaked_columns) == 0

# Check 5: Attendance percentage is within valid range
valid_attendance = features["attendance_percentage"].dropna().between(0, 100)
print("Invalid Attendance Percentages:", (~valid_attendance).sum())
assert valid_attendance.all()

# Check 6: Assessment percentage is within valid range
valid_assessment = features[
    "average_assessment_percentage"
].dropna().between(0, 100)

print("Invalid Assessment Percentages:", (~valid_assessment).sum())
assert valid_assessment.all()

# Check 7: Ground truth has unique student IDs
print("Ground Truth Records:", len(ground_truth))
print(
    "Duplicate Ground Truth IDs:",
    ground_truth["student_id"].duplicated().sum()
)
assert ground_truth["student_id"].is_unique

# Check 8: Ground truth labels are 0, 1 or missing
valid_labels = ground_truth["at_risk"].dropna().isin([0, 1])
print("Invalid Ground Truth Labels:", (~valid_labels).sum())
assert valid_labels.all()

# Check 9: Every feature student exists in ground truth
missing_labels = set(features["student_id"]) - set(ground_truth["student_id"])
print("Students Missing from Ground Truth:", len(missing_labels))
assert len(missing_labels) == 0

print("\nSUCCESS: Feature validation passed!")
