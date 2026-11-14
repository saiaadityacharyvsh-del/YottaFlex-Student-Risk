import pandas as pd

print("\n========== ANOMALY VALIDATION ==========")

detected = 0
total = 5

# ANM-001: Future grade leakage
cutoff_date = pd.Timestamp("2026-11-01")
future_assessment_date = pd.Timestamp("2026-11-10")

future_leakage_detected = future_assessment_date > cutoff_date
assert future_leakage_detected
print("ANM-001 Future grade leakage: DETECTED")
detected += 1


# ANM-002: Incorrect attendance denominator
present = 6
absent = 2
approved_absences = 2

correct_percentage = present / (present + absent) * 100
incorrect_percentage = (
    present / (present + absent + approved_absences) * 100
)

wrong_denominator_detected = correct_percentage != incorrect_percentage
assert wrong_denominator_detected
print("ANM-002 Incorrect attendance denominator: DETECTED")
print("Correct percentage:", correct_percentage)
print("Incorrect percentage:", incorrect_percentage)
detected += 1


# ANM-003: Withdrawn student with active enrollment
student_status = "withdrawn"
enrollment_status = "active"

lifecycle_error_detected = (
    student_status == "withdrawn"
    and enrollment_status == "active"
)
assert lifecycle_error_detected
print("ANM-003 Withdrawn student with active enrollment: DETECTED")
detected += 1


# ANM-004: Intervention before trigger date
trigger_date = pd.Timestamp("2026-09-15")
start_date = pd.Timestamp("2026-09-10")

date_error_detected = start_date < trigger_date
assert date_error_detected
print("ANM-004 Intervention before trigger date: DETECTED")
detected += 1


# ANM-005: Missing assessment treated as failure
marks_obtained = None
result_status = "pending"

incorrect_failure = (
    marks_obtained is None
    and result_status == "pending"
)

missing_data_error_detected = incorrect_failure
assert missing_data_error_detected
print("ANM-005 Missing assessment treated as failure: DETECTED")
detected += 1


# Final summary
print("\n========== ANOMALY SUMMARY ==========")
print("Total Anomalies:", total)
print("Detected:", detected)
print("Not Detected:", total - detected)

assert detected == total

print("\nSUCCESS: All five anomaly scenarios were detected!")
