# YottaFlex – Student Risk Data System

## 1. Project Overview

YottaFlex is a synthetic student-risk data generation and feature engineering project.

It generates student, course, enrollment, attendance, assessment, LMS activity, support case, intervention, and outcome records. It validates data quality and relationships and builds student-level features for risk analysis.

All generated records are synthetic. No real student personal data is used.

## 2. Technology Stack

- Python
- Pandas
- Faker
- Flask
- Flask-SQLAlchemy
- SQLite
- Pytest

## 3. Dataset Configuration

The generator supports two modes:

**Starter dataset**
```powershell
python generator/generate_data.py starter
```

**Full dataset**
```powershell
python generator/generate_data.py full
```

Full dataset configuration:

| Entity | Target records |
|---|---:|
| Students | 5,000 |
| Courses | 200 |
| Enrollments | 20,000 |
| Assessments | 600 |
| Assessment results | 60,000 |
| LMS activities | 100,000 |
| Attendance events | Generated across the academic year |
| Support cases | Generated per student |
| Interventions | Generated per student |
| Outcomes | Generated for eligible completed interventions |

Random seed: `20261022`

Academic year: August 1, 2026 – July 31, 2027.

## 4. Feature Engineering

Run:

```powershell
python generator/build_features.py
```

Output: `data/generated/student_risk_features.csv`

Features include attendance, assessment history, and LMS activity.

Important rules:
- Historical feature cutoff: November 1, 2026.
- Future assessment records are excluded from historical features.
- Approved absences are excluded from the attendance percentage denominator.
- Missing assessment information is not automatically treated as failure.
- Missingness indicators are retained.

## 5. Ground Truth

Output: `data/generated/ground_truth.csv`

Future evaluation date: November 10, 2026.

Students are labelled at risk when an evaluated future result contains a submitted score below 50 or a missed assessment. Students without evaluated results remain unlabelled.

Ground-truth labels are kept separate from historical features. These are synthetic evaluation labels, not validated real-world predictions.

## 6. Data Dictionary

See `docs/data_dictionary.md` for entity fields, ID formats, allowed values, relationships, and validation rules.

## 7. Anomaly Testing

See `docs/anomaly_catalog.md`.

Five scenarios are covered:
1. Future assessment grade leakage.
2. Incorrect attendance denominator.
3. Withdrawn student with active enrollment.
4. Intervention before trigger date.
5. Missing assessment interpreted as failure.

Run:

```powershell
python tests/validate_anomalies.py
```

These are isolated scenario-level checks. They do not modify the clean baseline datasets.

## 8. Validation

Run all validation scripts:

```powershell
python tests/run_all_validations.py
```

Latest recorded result:
- Total scripts: 12
- Passed: 12
- Failed: 0

Run the validation command again after regenerating data.

## 9. Installation and Setup

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Generate data, build features, and validate:

```powershell
python generator/generate_data.py full
python generator/build_features.py
python tests/run_all_validations.py
```

## 10. Flask Application

The project includes Flask and SQLAlchemy model definitions for the core entities.

Start the application:

```powershell
python app.py
```

Local development address: `http://127.0.0.1:5000`

## 11. Limitations

- All records are synthetic.
- Risk labels are rule-based evaluation targets, not proof of predictive model performance.
- Anomaly tests are isolated scenario checks, not full end-to-end fault injection.
- The current focus is data generation, feature engineering, data quality, and validation.

## 12. Reproducibility

The fixed random seed supports repeatable data generation.

For reproducibility testing, generate the full dataset twice using the same code and seed, rebuild derived features, and compare SHA-256 hashes of the resulting CSV files.