
# YottaFlex Student Risk System
# Data Dictionary

## 1. Student

| Column | Data Type | Required | Description |
|---|---|---|---|
| student_id | String(20) | Yes | Unique student identifier |
| first_name | String(50) | Yes | Student first name |
| last_name | String(50) | Yes | Student last name |
| email | String(100) | No | Student email address |
| status | String(20) | Yes | Student lifecycle status |

## 2. Course

| Column | Data Type | Required | Description |
|---|---|---|---|
| course_id | String(20) | Yes | Unique course identifier |
| course_name | String(100) | Yes | Course name |
| department | String(50) | Yes | Academic department |
| credits | Integer | Yes | Course credit value |
| status | String(20) | Yes | Course lifecycle status |

## 3. Enrollment

| Column | Data Type | Required | Description |
|---|---|---|---|
| enrollment_id | String(60) | Yes | Unique enrollment identifier |
| student_id | String(20) | Yes | Reference to Student |
| course_id | String(20) | Yes | Reference to Course |
| term | String(20) | Yes | Academic term |
| enrollment_date | Date | Yes | Enrollment start date |
| end_date | Date | No | Enrollment end date |
| status | String(20) | Yes | Enrollment status |

## Remaining entities


## 4. AttendanceEvent

| Column | Data Type | Required | Description |
|---|---|---|---|
| attendance_id | String(100) | Yes | Unique attendance event ID |
| enrollment_id | String(60) | Yes | Reference to Enrollment |
| attendance_date | Date | Yes | Date of attendance |
| attendance_status | String(20) | Yes | Attendance status |
| recorded_at | DateTime | Yes | Time attendance was recorded |

Allowed attendance statuses:
- present
- absent
- approved_absence

## 5. Assessment

| Column | Data Type | Required | Description |
|---|---|---|---|
| assessment_id | String(30) | Yes | Unique assessment ID |
| course_id | String(20) | Yes | Reference to Course |
| assessment_name | String(100) | Yes | Assessment name |
| assessment_type | String(30) | Yes | Exam, quiz, assignment |
| total_marks | Float | Yes | Maximum marks |
| assessment_date | Date | Yes | Assessment date |
| status | String(20) | Yes | Assessment lifecycle status |

## 6. AssessmentResult

| Column | Data Type | Required | Description |
|---|---|---|---|
| result_id | String(30) | Yes | Unique result ID |
| assessment_id | String(30) | Yes | Reference to Assessment |
| enrollment_id | String(60) | Yes | Reference to Enrollment |
| marks_obtained | Float | No | Marks obtained |
| result_status | String(20) | Yes | Result status |
| submitted_at | DateTime | No | Submission timestamp |

## 7. LMSActivity

| Column | Data Type | Required | Description |
|---|---|---|---|
| activity_id | String(30) | Yes | Unique activity ID |
| student_id | String(20) | Yes | Reference to Student |
| enrollment_id | String(60) | No | Related enrollment |
| activity_type | String(30) | Yes | Type of LMS activity |
| activity_value | Float | No | Numeric activity measurement |
| activity_timestamp | DateTime | Yes | Activity timestamp |
| duration_minutes | Float | No | Activity duration in minutes |

## 8. SupportCase

| Column | Data Type | Required | Description |
|---|---|---|---|
| case_id | String(30) | Yes | Unique support case ID |
| student_id | String(20) | Yes | Reference to Student |
| case_type | String(30) | Yes | Type of support issue |
| description | Text | No | Issue description |
| priority | String(20) | Yes | Case priority |
| status | String(20) | Yes | Case lifecycle status |
| opened_at | DateTime | Yes | Case opening timestamp |
| closed_at | DateTime | No | Case closing timestamp |

## 9. Intervention

| Column | Data Type | Required | Description |
|---|---|---|---|
| intervention_id | String(30) | Yes | Unique intervention ID |
| student_id | String(20) | Yes | Reference to Student |
| case_id | String(30) | No | Related support case |
| intervention_type | String(50) | Yes | Type of intervention |
| description | Text | No | Intervention details |
| status | String(20) | Yes | Intervention status |
| trigger_date | Date | Yes | Risk trigger date |
| start_date | Date | No | Intervention start date |
| end_date | Date | No | Intervention end date |

## 10. Outcome

| Column | Data Type | Required | Description |
|---|---|---|---|
| outcome_id | String(30) | Yes | Unique outcome ID |
| student_id | String(20) | Yes | Reference to Student |
| intervention_id | String(30) | No | Related intervention |
| outcome_type | String(50) | Yes | Outcome category |
| description | Text | No | Outcome details |
| recorded_at | DateTime | Yes | Recording timestamp |
| evaluation_date | Date | No | Evaluation date |


---

# 11. Global Data Standards

## 11.1 Identifier Standards

| Entity | Primary Key Format |
|---|---|
| Student | STU-2026-000001 |
| Course | CRS-000001 |
| Enrollment | ENR-{student_id}-{course_id} |
| AttendanceEvent | ATT-{enrollment_id}-{date} |
| Assessment | ASM-{course_id}-{number} |
| AssessmentResult | RES-000001 |
| LMSActivity | LMS-000001 |
| SupportCase | SUP-000001 |
| Intervention | INT-2026-000001 |
| Outcome | OUT-000001 |

All primary keys must be unique, non-null, immutable, and follow their defined formats.

## 11.2 Primary and Foreign Key Rules

- Every entity must have a primary key.
- Foreign keys must reference existing records.
- Student IDs in Enrollment must reference Student.
- Course IDs in Enrollment must reference Course.
- Enrollment IDs in AttendanceEvent must reference Enrollment.
- Course IDs in Assessment must reference Course.
- Assessment and Enrollment IDs in AssessmentResult must reference their respective entities.
- Student and Enrollment IDs in LMSActivity must reference valid records.
- Student IDs in SupportCase must reference Student.
- Student and optional Case IDs in Intervention must reference valid records.
- Student and optional Intervention IDs in Outcome must reference valid records.
- An intervention linked to a support case must belong to the same student.

## 11.3 Uniqueness Rules

- Student email addresses must be unique.
- One student cannot have duplicate enrollments in the same course and term.
- An enrollment can have only one attendance event per attendance date.
- Assessment IDs must be unique.
- An enrollment can have only one result per assessment.
- All event and transaction IDs must be unique.

## 11.4 Missing Value Rules

- Required fields must not contain null values.
- Optional fields may contain null values.
- Missing marks must not automatically be interpreted as zero.
- Missing attendance records must not automatically be interpreted as absences.
- A missing value must remain distinguishable from a genuine negative result.

## 11.5 Date Validation Rules

- Attendance dates cannot precede enrollment dates.
- Assessment submissions cannot precede the corresponding assessment date.
- Support case closing dates cannot precede opening dates.
- Intervention start dates cannot precede trigger dates.
- Intervention end dates cannot precede start dates.
- Outcome evaluation dates cannot precede intervention completion dates.

## 11.6 Data Provenance

All records are synthetically generated using Python, Pandas, and Faker.

Random seed: 20261022

No real student personal records are used in this dataset.



# 12. Allowed Values and Validation Rules

## 12.1 Student

- status: `active`, `withdrawn`
- email must follow a valid email format.
- email must be unique.

## 12.2 Course

- status: `active`
- credits: 2, 3, or 4.
- course_name must not be empty.

## 12.3 Enrollment

- status: `active`
- term: `2026-FALL`
- enrollment_date must be a valid date.
- end_date must be empty for active enrollments or must not precede enrollment_date.

## 12.4 AttendanceEvent

- attendance_status: `present`, `absent`, `approved_absence`
- attendance_date must not precede enrollment_date.
- One event per enrollment per date.

## 12.5 Assessment

- assessment_type: `quiz`, `assignment`, `exam`
- status: `completed`
- total_marks must be greater than zero.
- assessment_date must be a valid date.

## 12.6 AssessmentResult

- result_status: `submitted`, `missed`, `pending`
- marks_obtained must be between 0 and the assessment's total_marks.
- marks_obtained is required for submitted results.
- marks_obtained must be null for missed and pending results.
- submitted_at must be null when the result is not submitted.

## 12.7 LMSActivity

- activity_type:
  - `login`
  - `video_watched`
  - `resource_downloaded`
  - `assignment_viewed`
  - `forum_post`
- activity_value: numeric value between 1 and 100 in the current generator.
- duration_minutes: numeric value between 1 and 90 minutes.
- activity_timestamp must not precede enrollment_date.

## 12.8 SupportCase

- case_type: `academic`, `financial`, `technical`, `personal`, `attendance`
- priority: `low`, `medium`, `high`
- status: `open`, `in_progress`, `resolved`, `closed`
- closed_at must be present for resolved or closed cases.
- closed_at must be null for open or in-progress cases.

## 12.9 Intervention

- intervention_type:
  - `academic_counselling`
  - `mentoring`
  - `attendance_followup`
  - `financial_assistance`
  - `learning_support`
- status: `planned`, `in_progress`, `completed`, `cancelled`
- start_date must not precede trigger_date.
- completed interventions must have start_date and end_date.
- end_date must not precede start_date.

## 12.10 Outcome

- outcome_type:
  - `attendance_improved`
  - `performance_improved`
  - `course_completed`
  - `no_improvement`
  - `student_withdrawn`
- An outcome must reference a valid student.
- When linked to an intervention, the intervention must belong to the same student.
- Outcomes linked to completed interventions must not be evaluated before intervention completion.

