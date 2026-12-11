# YottaFlex – Student Risk Intelligence Dashboard

A Flask dashboard built on the YottaFlex synthetic student-risk dataset. It provides an at-a-glance risk overview, historical attendance trend, department coverage, searchable student directory, and individual learner profiles.

**All records in this project are synthetic. No real student personal data is used.**

## Dashboard features

- Overview of 5,000 students and active-student count
- Rule-based High / Medium / Low risk distribution
- Monthly attendance trend calculated from attendance events
- Department enrollment coverage
- Search by student name, ID, or email
- Filter by risk level and student status
- Paginated student directory
- Individual profile with risk signals, courses, recent attendance, and assessment history
- Health endpoint at `/health`

## Technology

- Python and Flask
- SQLite
- Bootstrap 5 and custom CSS
- Chart.js
- Gunicorn for production serving

## Dataset

The dashboard uses the full generated SQLite dataset in `data/generated/seed_data.db` when available locally. That file is intentionally excluded from normal Git tracking because it is approximately 130 MB.

For deployment, `data/dashboard_seed.db.gz` is included in the repository. It is a compressed copy of the synthetic seed database (approximately 19 MB). On first startup, the app expands it to `/tmp/yottaflex_dashboard.db` and opens it read-only. This avoids requiring a persistent database disk for the demonstration dashboard.

Dataset counts recorded in the supplied project:
- 5,000 students
- 200 courses
- 20,000 enrollments
- 986,314 attendance events
- 600 assessments
- 60,000 assessment results
- 100,000 LMS activity records
- 5,008 support cases
- 5,012 interventions
- 873 outcomes
- 5,000 student feature rows
- 5,000 ground-truth rows

The database is a packaged snapshot. The dashboard does not modify student records.

## Risk indicator methodology

The displayed score is a transparent demonstration indicator, **not a trained machine-learning prediction** and not a validated real-world student-risk assessment.

| Historical signal | Points |
|---|---:|
| Attendance below 60% | +40 |
| Attendance from 60% to below 75% | +25 |
| Assessment average below 50% | +35 |
| Assessment average from 50% to below 60% | +20 |
| LMS activities below 5 | +25 |
| LMS activities from 5 to below 10 | +15 |
| Each missed assessment | +5, capped at +15 |

The score is capped at 100:
- **High:** 60–100
- **Medium:** 30–59
- **Low:** 0–29

Only available historical features contribute points. Missing attendance or assessment data is not automatically treated as failure. The dashboard methodology is separate from the project's held-out future `ground_truth` labels; those labels are not used to calculate the displayed score.

## Run locally (Windows PowerShell)

1. Open the project folder in VS Code.
2. Create a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

4. Start the app:

   ```powershell
   python app.py
   ```

5. Open `http://127.0.0.1:5000`.

If you have the full local database at `data/generated/seed_data.db`, the app uses it directly. Otherwise it expands the committed gzip seed file on first startup.

## Deploy to Render

The included [render.yaml](render.yaml) blueprint configures a free web service.

1. Push the project to GitHub. Make sure `data/dashboard_seed.db.gz` is included in the commit. Do **not** add the 130 MB uncompressed `seed_data.db` or the 102 MB raw `attendance_events.csv` to GitHub.
2. In Render, choose **New + → Blueprint** and connect the repository.
3. Render will use `render.yaml`; confirm that the service plan is **Free** and apply the blueprint.

The first startup expands the compressed seed database, so allow a little extra startup time. Free services may spin down after inactivity and take longer to wake. Open the generated `onrender.com` URL and check that the overview cards and student directory load.

No persistent disk is required for this read-only demo. Render's temporary filesystem is sufficient because the packaged database is re-expanded on each fresh instance. If you later add editing, uploads, or live data ingestion, move to a persistent managed database rather than writing into this packaged snapshot.

## API routes

- `GET /api/overview` – KPI, risk distribution, attendance trend, departments, and priority students
- `GET /api/students?q=&risk=&status=&page=&per_page=` – filtered and paginated student list
- `GET /api/students/<student_id>` – individual student profile
- `GET /health` – application/database health

## Existing data-generation and validation workflow

The original generator, feature engineering scripts, data dictionary, anomaly catalog, reproducibility notes, and validation scripts are retained. See `docs/` and `generator/`.

For the original data workflow, follow the commands in the relevant scripts and documentation. The dashboard does not regenerate or overwrite those datasets.

## Limitations

- Synthetic data only.
- Risk score is a simple explainable rule-based indicator, not a trained or validated model.
- Ground-truth labels are future evaluation targets and are kept separate from the displayed historical risk score.
- The packaged dashboard database is read-only and represents a fixed snapshot.
