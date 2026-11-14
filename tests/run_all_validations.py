
import subprocess
import sys
from pathlib import Path

# Find the main project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEST_FOLDER = PROJECT_ROOT / "tests"

validation_scripts = [
    "validate_students.py",
    "validate_enrollments.py",
    "validate_attendance.py",
    "validate_assessments.py",
    "validate_assessment_results.py",
    "validate_lms_activities.py",
    "validate_support_cases.py",
    "validate_relationships.py",
    "validate_interventions.py",
    "validate_outcomes.py",
    "validate_features.py",
    "validate_anomalies.py"
]

passed = 0
failed = 0

print("\n========== MASTER VALIDATION ==========")

for script in validation_scripts:
    script_path = TEST_FOLDER / script

    print(f"\nRunning: {script}")
    print("-" * 50)

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.stderr:
        print("ERROR DETAILS:")
        print(result.stderr)

    # Check both the process result and validation message
    if (
        result.returncode == 0
        and "SUCCESS:" in result.stdout
        and "FAILED:" not in result.stdout
    ):
        passed += 1
        print("RESULT: PASSED")
    else:
        failed += 1
        print("RESULT: FAILED")

print("\n========== FINAL SUMMARY ==========")
print("Total Scripts:", len(validation_scripts))
print("Passed:", passed)
print("Failed:", failed)

if failed == 0:
    print("\nALL VALIDATION SCRIPTS PASSED!")
else:
    print("\nSOME VALIDATIONS FAILED. Please review the output.")
