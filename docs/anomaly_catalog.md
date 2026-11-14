# Anomaly and Edge-Case Catalogue

These scenarios represent deliberately invalid records used for testing.
They are isolated test cases and are NOT injected into the clean baseline
datasets or used as model features.

| Anomaly ID | Entity | Scenario | Expected Detection |
|---|---|---|---|
| ANM-001 | AssessmentResult | A future assessment grade dated after the feature cutoff is included in risk features. | Reject any feature input dated after 2026-11-01. |
| ANM-002 | AttendanceEvent | Attendance percentage uses all sessions, including approved absences, as the denominator. | Calculate present / (present + absent) × 100. |
| ANM-003 | Student / Enrollment | A withdrawn student still has an active enrollment. | Flag inconsistent student and enrollment lifecycle states. |
| ANM-004 | Intervention | An intervention starts before its trigger date. | Require start_date to be on or after trigger_date. |
| ANM-005 | AssessmentResult | Missing assessment data is treated as a failing score or at-risk label. | Keep missing data separate from a confirmed failure; use an unknown/unlabelled state. |

## Test policy

1. Generate valid baseline records first.
2. Keep anomaly fixtures separate from production-style generated data.
3. Label each scenario with a stable anomaly ID.
4. Verify that the relevant validation rule detects each scenario.
5. Never use anomaly fixtures as training features or ground-truth labels.

## Current feature pipeline rules

- Feature cutoff: 2026-11-01.
- Future evaluation assessment date: 2026-11-10.
- Approved absences are excluded from the attendance percentage denominator.
- Missing assessment results remain missing; they are not automatically failures.
