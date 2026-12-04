import os
import sqlite3
import gzip
import shutil
from contextlib import contextmanager
from flask import Flask, render_template, request, jsonify, abort
from config import Config

app = Flask(__name__)
app.config.from_object(Config)


def resolve_database_path():
    """Use a local full DB when present, otherwise unpack the committed gzip seed."""
    configured = app.config.get("DATABASE_PATH")
    if configured and os.path.exists(configured):
        return configured
    compressed = app.config["DATABASE_GZIP_PATH"]
    if not os.path.exists(compressed):
        raise RuntimeError(f"Dashboard database not found: {configured} or {compressed}")
    target = app.config["RUNTIME_DATABASE_PATH"]
    if not os.path.exists(target) or os.path.getsize(target) == 0:
        temporary = target + ".tmp"
        with gzip.open(compressed, "rb") as source, open(temporary, "wb") as dest:
            shutil.copyfileobj(source, dest)
        os.replace(temporary, target)
    return target


@contextmanager
def get_db():
    """Open and always close the packaged synthetic dataset in read-only mode."""
    db_path = resolve_database_path()
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def risk_for(row):
    """Transparent dashboard indicator; not a trained prediction model."""
    score = 0
    reasons = []
    attendance = row["attendance_percentage"]
    assessment = row["average_assessment_percentage"]
    lms = row["total_lms_activities"] or 0
    missed = row["missed_assessments"] or 0

    if attendance is not None:
        if attendance < 60:
            score += 40
            reasons.append("Very low attendance")
        elif attendance < 75:
            score += 25
            reasons.append("Low attendance")
    if assessment is not None:
        if assessment < 50:
            score += 35
            reasons.append("Low assessment average")
        elif assessment < 60:
            score += 20
            reasons.append("Below-average assessment score")
    if lms < 5:
        score += 25
        reasons.append("Very low LMS activity")
    elif lms < 10:
        score += 15
        reasons.append("Low LMS activity")
    if missed > 0:
        score += min(15, missed * 5)
        reasons.append(f"{missed} missed assessment(s)")

    score = min(score, 100)
    level = "High" if score >= 60 else ("Medium" if score >= 30 else "Low")
    if not reasons:
        reasons = ["No major warning indicators in available features"]
    return score, level, reasons


def student_rows(conn, search="", risk="All", status="All"):
    sql = """
        SELECT s.student_id, s.first_name, s.last_name, s.email, s.status,
               f.attendance_percentage, f.average_assessment_percentage,
               f.total_lms_activities, f.missed_assessments,
               f.assessment_data_missing, f.attendance_data_missing
        FROM students s
        LEFT JOIN student_risk_features f ON f.student_id = s.student_id
        WHERE 1=1
    """
    params = []
    if search:
        term = f"%{search.strip()}%"
        sql += " AND (s.student_id LIKE ? OR s.first_name LIKE ? OR s.last_name LIKE ? OR s.email LIKE ?)"
        params.extend([term, term, term, term])
    if status in ("active", "withdrawn"):
        sql += " AND s.status = ?"
        params.append(status)
    sql += " ORDER BY s.student_id"
    rows = conn.execute(sql, params).fetchall()
    results = []
    for row in rows:
        item = dict(row)
        score, level, reasons = risk_for(item)
        item.update(risk_score=score, risk_level=level, risk_reasons=reasons)
        if risk == "All" or level == risk:
            results.append(item)
    return results


@app.route("/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/api/overview")
def overview():
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        active = conn.execute("SELECT COUNT(*) FROM students WHERE status='active'").fetchone()[0]
        features = conn.execute("""
            SELECT f.*, s.status, s.first_name, s.last_name
            FROM student_risk_features f
            JOIN students s ON s.student_id = f.student_id
        """).fetchall()
        distribution = {"High": 0, "Medium": 0, "Low": 0}
        for row in features:
            _, level, _ = risk_for(row)
            distribution[level] += 1

        attendance = conn.execute("""
            SELECT attendance_date,
                   SUM(CASE WHEN attendance_status='present' THEN 1 ELSE 0 END) AS present,
                   SUM(CASE WHEN attendance_status='absent' THEN 1 ELSE 0 END) AS absent,
                   SUM(CASE WHEN attendance_status='approved_absence' THEN 1 ELSE 0 END) AS approved
            FROM attendance_events
            GROUP BY attendance_date ORDER BY attendance_date
        """).fetchall()
        # Aggregate daily records into calendar months for a readable trend.
        monthly = {}
        for r in attendance:
            month = r["attendance_date"][:7]
            slot = monthly.setdefault(month, [0, 0])
            slot[0] += r["present"] or 0
            slot[1] += r["absent"] or 0
        trend_labels = sorted(monthly)
        trend_values = [
            round(monthly[m][0] * 100 / (monthly[m][0] + monthly[m][1]), 1)
            if monthly[m][0] + monthly[m][1] else 0 for m in trend_labels
        ]

        departments = conn.execute("""
            SELECT c.department, COUNT(DISTINCT e.student_id) AS students
            FROM enrollments e JOIN courses c ON c.course_id=e.course_id
            GROUP BY c.department ORDER BY students DESC LIMIT 7
        """).fetchall()
        risk_features = []
        for r in features:
            d = dict(r)
            score, level, reasons = risk_for(d)
            if level == "High":
                risk_features.append((score, d, reasons))
        risk_features.sort(key=lambda x: x[0], reverse=True)
        top = [{
            "student_id": r[1]["student_id"],
            "name": f'{r[1]["first_name"]} {r[1]["last_name"]}',
            "score": r[0], "reasons": r[2][:2]
        } for r in risk_features[:8]]

        missing = conn.execute("""
            SELECT SUM(CASE WHEN attendance_data_missing=1 THEN 1 ELSE 0 END),
                   SUM(CASE WHEN assessment_data_missing=1 THEN 1 ELSE 0 END)
            FROM student_risk_features
        """).fetchone()

    return jsonify({

        "total_students": total, "active_students": active,
        "risk_distribution": distribution,
        "attendance_labels": trend_labels, "attendance_values": trend_values,
        "departments": [{"name": r["department"], "students": r["students"]} for r in departments],
        "top_risk_students": top,
        "attendance_missing": missing[0] or 0, "assessment_missing": missing[1] or 0
    })


@app.route("/api/students")
def students_api():
    search = request.args.get("q", "")
    risk = request.args.get("risk", "All")
    status = request.args.get("status", "All")
    page = max(1, request.args.get("page", 1, type=int))
    per_page = min(100, max(5, request.args.get("per_page", 15, type=int)))
    with get_db() as conn:
        rows = student_rows(conn, search, risk, status)
    total = len(rows)
    start = (page - 1) * per_page
    return jsonify({
        "items": rows[start:start + per_page],
        "total": total, "page": page, "per_page": per_page,
        "pages": max(1, (total + per_page - 1) // per_page)
    })


@app.route("/api/students/<student_id>")
def student_detail(student_id):
    with get_db() as conn:
        row = conn.execute("""
            SELECT s.*, f.* FROM students s
            LEFT JOIN student_risk_features f ON f.student_id=s.student_id
            WHERE s.student_id=?
        """, (student_id,)).fetchone()
        if not row:
            abort(404)
        d = dict(row)
        score, level, reasons = risk_for(d)
        course_rows = conn.execute("""
            SELECT c.course_name, c.department, e.status AS enrollment_status
            FROM enrollments e JOIN courses c ON c.course_id=e.course_id
            WHERE e.student_id=? ORDER BY c.course_name
        """, (student_id,)).fetchall()
        recent_attendance = conn.execute("""
            SELECT a.attendance_date, a.attendance_status, c.course_name
            FROM attendance_events a
            JOIN enrollments e ON e.enrollment_id=a.enrollment_id
            JOIN courses c ON c.course_id=e.course_id
            WHERE e.student_id=? ORDER BY a.attendance_date DESC LIMIT 12
        """, (student_id,)).fetchall()
        recent_results = conn.execute("""
            SELECT a.assessment_name, a.assessment_date, r.marks_obtained,
                   a.total_marks, r.result_status
            FROM assessment_results r
            JOIN assessments a ON a.assessment_id=r.assessment_id
            JOIN enrollments e ON e.enrollment_id=r.enrollment_id
            WHERE e.student_id=? ORDER BY a.assessment_date DESC LIMIT 10
        """, (student_id,)).fetchall()
    return jsonify({
        "student": {
            "student_id": d["student_id"], "name": f'{d["first_name"]} {d["last_name"]}',
            "email": d["email"], "status": d["status"], "risk_score": score,
            "risk_level": level, "risk_reasons": reasons,
            "attendance": d["attendance_percentage"],
            "assessment_average": d["average_assessment_percentage"],
            "lms_activities": d["total_lms_activities"] or 0,
            "missed_assessments": d["missed_assessments"] or 0,
            "attendance_data_missing": bool(d["attendance_data_missing"]),
            "assessment_data_missing": bool(d["assessment_data_missing"])
        },
        "courses": [dict(r) for r in course_rows],
        "attendance": [dict(r) for r in recent_attendance],
        "assessments": [dict(r) for r in recent_results]
    })


@app.route("/health")
def health():
    try:
        with get_db() as conn:
            conn.execute("SELECT 1")
        return jsonify(status="ok", database="connected")
    except Exception as exc:
        return jsonify(status="error", message=str(exc)), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
