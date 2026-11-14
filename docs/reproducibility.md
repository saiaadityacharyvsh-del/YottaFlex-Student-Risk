
# Reproducibility and Data Source Manifest

## 1. Data provenance

All datasets in this project are synthetically generated.

- No real student personal data was used.
- Student names and email addresses are generated using Faker.
- Records are generated using Python and Pandas.
- No external dataset was used.

## 2. Reproducibility configuration

| Setting | Value |
|---|---|
| Random seed | 20261022 |
| Generator | generator/generate_data.py |
| Dataset mode | full |
| Students | 5,000 |
| Courses | 200 |
| Enrollments | 20,000 |
| Academic year | 2026-08-01 to 2027-07-31 |
| Feature cutoff | 2026-11-01 |
| Ground truth date | 2026-11-10 |

## 3. Generation commands

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Generate source datasets:

```powershell
python generator/generate_data.py full
```

Generate features and ground truth:

```powershell
python generator/build_features.py
```

Export JSON and SQLite:

```powershell
python generator/export_formats.py
```

Run all validations:

```powershell
python tests/run_all_validations.py
```

Verify SQLite:

```powershell
python tests/verify_sqlite.py
```

## 4. Dataset inventory

| Dataset | Rows |
|---|---:|
| Students | 5,000 |
| Courses | 200 |
| Enrollments | 20,000 |
| Attendance events | 986,314 |
| Assessments | 600 |
| Assessment results | 60,000 |
| LMS activities | 100,000 |
| Support cases | 5,008 |
| Interventions | 5,012 |
| Outcomes | 873 |
| Student risk features | 5,000 |
| Ground truth | 5,000 |

## 5. Export formats

- CSV files: data/generated/
- JSON files: data/generated/json/
- SQLite database: data/generated/seed_data.db

The SQLite database contains 12 tables.

## 6. Reproducibility verification

SHA-256 checksums were generated before and after regenerating the full dataset.

Files used for comparison:

- data/baseline_hashes.csv
- data/current_hashes.csv

The PowerShell Compare-Object command returned no differences.

Result: All 12 CSV files were byte-for-byte identical after regeneration.

## 7. Validation results

Final validation:

- Validation scripts: 12
- Passed: 12
- Failed: 0

All five documented anomaly scenarios were detected by the isolated anomaly tests.

Note: These anomaly tests are scenario-level tests, not end-to-end fault injection into the complete generated dataset.

## 8. Limitations

- All data is synthetic and does not represent real student populations.
- Ground-truth labels are rule-based synthetic labels.
- Anomaly scenarios are tested independently.
- Synthetic risk distributions should not be interpreted as real-world predictions.
