"""
MGT590 Offline-First STEM Platform — Python Backend with SQLite
================================================================
A lightweight Flask server that provides SQLite persistence for the
offline-first research dashboard. Runs entirely on localhost — no
internet connection required.

Endpoints:
  GET/POST/DELETE  /api/participants
  GET/POST/DELETE  /api/scores
  GET/POST/DELETE  /api/observations
  GET/POST/DELETE  /api/tests
  GET/POST/DELETE  /api/changelog
  GET/POST         /api/exportlog
  GET              /api/export/<type>   (CSV download)
  GET              /api/stats           (dashboard summary)
  GET              /                    (serves dashboard/index.html)

Run:  python server.py
Then open: http://127.0.0.1:5001
"""

import csv
import io
import os
import sqlite3
import secrets
import hmac
import time
import re
import json

# Load local secrets from .env when present. Real environment variables take precedence.
def load_local_env():
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if not os.path.isfile(env_path):
        return
    with open(env_path, "r", encoding="utf-8") as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value

load_local_env()

from collections import defaultdict, deque
from functools import wraps
from datetime import datetime, timezone
from flask import Flask, request, jsonify, send_file, Response, session, redirect, url_for, render_template_string
import config

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_DIR = os.path.join(BASE_DIR, "dashboard")
DB_PATH = str(config.DB_PATH)
SCHEMA_PATH = os.path.join(BASE_DIR, "data-layer", "schema.sql")

app = Flask(__name__)
app.secret_key = os.environ.get("ARP_SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict", SESSION_COOKIE_SECURE=os.environ.get("ARP_HTTPS", "0") == "1")
_login_attempts = defaultdict(deque)

@app.before_request
def protect_staff_routes():
    if os.environ.get("ARP_MODE", "development") == "pilot":
        return jsonify({"error": "Pilot mode is disabled pending readiness and ethics verification"}), 503
    if request.path == "/login" or request.path == "/logout" or request.path in ("/", "/tools/water-calculator") or request.path.startswith("/assets/") or request.path.startswith("/projects/"):
        if request.method == "POST":
            supplied = request.form.get("csrf", "") or request.headers.get("X-CSRF-Token", "")
            if not supplied or not hmac.compare_digest(supplied, session.get("csrf_token", "")):
                return "CSRF token missing or invalid", 403
        return None
    # Legacy research APIs are not enabled in the educational preview.
    # The original schema and research consent/withdrawal workflow remain unverified.
    if request.path.startswith("/api/"):
        if session.get("role") not in ("researcher", "admin"):
            return jsonify({"error": "Researcher authentication required"}), 401
        return jsonify({"error": "Research data collection disabled in this preview"}), 503
    if request.path == "/facilitator" and session.get("role") not in ("teacher", "facilitator", "researcher", "admin"):
        return redirect(url_for("login", next="/facilitator"))
    if request.path == "/research" and session.get("role") not in ("researcher", "admin"):
        return redirect(url_for("login", next="/research"))
    if request.path in ("/research", "/pilot-readiness", "/resources/water-smart-module-draft") or request.path.startswith("/api/") or request.path.startswith("/downloads/"):
        if session.get("role") not in ("researcher", "admin", "teacher", "facilitator"):
            if request.path.startswith("/api/"):
                return jsonify({"error": "Staff authentication required"}), 401
            return redirect(url_for("login", next=request.path))
    if request.method in {"POST", "PUT", "PATCH", "DELETE"} and request.path.startswith("/api/"):
        supplied = request.headers.get("X-CSRF-Token", "")
        if not supplied or not hmac.compare_digest(supplied, session.get("csrf_token", "")):
            return jsonify({"error": "CSRF token missing or invalid"}), 403

@app.after_request
def security_headers(response):
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; font-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    if not session.get("csrf_token"):
        session["csrf_token"] = secrets.token_urlsafe(32)
    response.headers["X-CSRF-Token"] = session["csrf_token"]
    return response

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        next_path = request.args.get("next", "/facilitator")
        session.setdefault("csrf_token", secrets.token_urlsafe(32))
        if not re.fullmatch(r"/[A-Za-z0-9/_-]*", next_path) or next_path.startswith("//"):
            next_path = "/research"
        return """<!doctype html><html><meta charset=utf-8><title>Staff sign in</title><meta name=viewport content='width=device-width,initial-scale=1'><main style='max-width:28rem;margin:4rem auto;font:16px system-ui'><h1>Staff sign in</h1><p>Use the staff password configured by the administrator.</p><form method=post><label>Role <select name=role><option>teacher</option><option>facilitator</option><option>researcher</option><option>admin</option></select></label><p><label>Password <input type=password name=password required autocomplete=current-password></label></p><input type=hidden name=csrf value='""" + session.get("csrf_token", "") + "'><input type=hidden name=next value='" + next_path + "'><button>Sign in</button></form></main></html>"
    now = time.monotonic()
    attempts = _login_attempts[request.remote_addr or "unknown"]
    while attempts and now - attempts[0] > 300:
        attempts.popleft()
    if len(attempts) >= 5:
        return "Too many sign-in attempts. Try again in five minutes.", 429
    role = request.form.get("role", "")
    configured = {"admin": os.environ.get("ARP_ADMIN_PASSWORD"), "researcher": os.environ.get("ARP_RESEARCHER_PASSWORD"), "teacher": os.environ.get("ARP_TEACHER_PASSWORD"), "facilitator": os.environ.get("ARP_FACILITATOR_PASSWORD")}.get(role)
    if configured and hmac.compare_digest(request.form.get("password", "").encode("utf-8"), configured.encode("utf-8")):
        attempts.clear()
        session.clear(); session["role"] = role; session["actor"] = role; session["csrf_token"] = secrets.token_urlsafe(32)
        target = request.form.get("next", "/research")
        if not re.fullmatch(r"/[A-Za-z0-9/_-]*", target) or target.startswith("//"): target = "/facilitator"
        return redirect("/facilitator" if role in ("teacher", "facilitator") and target == "/research" else target)
    attempts.append(now)
    return "Sign in failed. Check credentials and staff role configuration.", 401

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    if not os.path.exists(DB_PATH):
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        conn = get_conn()
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
        conn.close()
        print(f"[+] SQLite database initialized: {DB_PATH}")


def row_to_dict(row):
    return {key: row[key] for key in row.keys()}


# ──────────────────────────────────────────────────────────────
# Participants
# ──────────────────────────────────────────────────────────────
@app.route("/api/participants", methods=["GET"])
def api_get_participants():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM participant ORDER BY participant_code").fetchall()
    conn.close()
    return jsonify([row_to_dict(r) for r in rows])


@app.route("/api/participants", methods=["POST"])
def api_create_participant():
    data = request.get_json(force=True)
    code = data.get("code", "").strip().upper()
    if not code:
        return jsonify({"error": "Participant code is required"}), 400
    conn = get_conn()
    try:
        conn.execute(
            """INSERT INTO participant
               (participant_code, cohort_code, grade_level, consent_status, assent_status, enrolled_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                code,
                data.get("cohort", ""),
                int(data.get("grade", 0)) if data.get("grade") else 0,
                data.get("consent", "pending"),
                data.get("assent", "pending"),
                datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            ),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": "Participant code already exists"}), 409
    conn.close()
    return jsonify({"code": code}), 201


@app.route("/api/participants/<code>", methods=["DELETE"])
def api_delete_participant(code):
    conn = get_conn()
    conn.execute("UPDATE participant SET consent_status='withdrawn', withdrawn_at=datetime('now','utc') WHERE participant_code = ?", (code,))
    conn.commit()
    conn.close()
    return jsonify({"status": "deleted"})

# ──────────────────────────────────────────────────────────────
# Scores
# ──────────────────────────────────────────────────────────────
@app.route("/api/scores", methods=["GET"])
def api_get_scores():
    assessment_type = request.args.get("type")
    conn = get_conn()
    if assessment_type:
        rows = conn.execute(
            "SELECT * FROM assessment_session WHERE assessment_type = ? ORDER BY session_date",
            (assessment_type,),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM assessment_session ORDER BY session_date").fetchall()
    result = []
    for r in rows:
        sess = row_to_dict(r)
        crit_rows = conn.execute(
            "SELECT criterion_number, score FROM rubric_score WHERE session_id = ? ORDER BY criterion_number",
            (sess["session_id"],),
        ).fetchall()
        scores = {cr["criterion_number"]: cr["score"] for cr in crit_rows}
        sess["scores"] = scores
        sess["total"] = sum(scores.values())
        sess["participantCode"] = sess["participant_code"]
        sess["assessmentType"] = sess["assessment_type"]
        sess["rubricVersion"] = sess["rubric_version"]
        sess["sessionDate"] = sess["session_date"]
        sess["scoredBy"] = sess["scored_by"]
        sess["isComplete"] = bool(sess["is_complete"])
        sess["missingReason"] = sess["missing_reason"] or ""
        sess["id"] = sess["session_id"]
        result.append(sess)
    conn.close()
    return jsonify(result)


@app.route("/api/scores", methods=["POST"])
def api_create_score():
    data = request.get_json(force=True)
    code = data.get("participantCode", "").strip().upper()
    atype = data.get("assessmentType", "baseline")
    scorer = data.get("scoredBy", "").strip()
    date = data.get("sessionDate", datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    scores = data.get("scores", {})
    notes = data.get("notes", "")
    missing = data.get("missingReason", "")

    if not code or not scorer or not date:
        return jsonify({"error": "Participant code, scorer code, and date are required"}), 400

    conn = get_conn()
    existing = conn.execute(
        "SELECT session_id FROM assessment_session WHERE participant_code = ? AND assessment_type = ?",
        (code, atype),
    ).fetchone()
    if existing:
        conn.execute("DELETE FROM rubric_score WHERE session_id = ?", (existing["session_id"],))
        conn.execute("DELETE FROM assessment_session WHERE session_id = ?", (existing["session_id"],))

    cur = conn.execute(
        """INSERT INTO assessment_session
           (participant_code, assessment_type, task_version, rubric_version, session_date,
            scored_by, is_complete, missing_reason, notes)
           VALUES (?, ?, '1.0', '1.0', ?, ?, ?, ?, ?)""",
        (
            code, atype, date, scorer,
            1 if len(scores) == 5 else 0,
            missing,
            notes,
        ),
    )
    session_id = cur.lastrowid
    for num in sorted(scores.keys()):
        conn.execute(
            """INSERT INTO rubric_score
               (session_id, criterion_number, criterion_label, score)
               VALUES (?, ?, ?, ?)""",
            (session_id, int(num), f"Criterion {num}", int(scores[num])),
        )
    conn.commit()
    conn.close()
    return jsonify({"id": session_id, "status": "saved"}), 201


@app.route("/api/scores/<int:score_id>", methods=["DELETE"])
def api_delete_score(score_id):
    conn = get_conn()
    conn.execute("DELETE FROM rubric_score WHERE session_id = ?", (score_id,))
    conn.execute("DELETE FROM assessment_session WHERE session_id = ?", (score_id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "deleted"})

# ──────────────────────────────────────────────────────────────
# Observations
# ──────────────────────────────────────────────────────────────
@app.route("/api/observations", methods=["GET"])
def api_get_observations():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM observation_event ORDER BY event_time DESC").fetchall()
    result = []
    for r in rows:
        d = row_to_dict(r)
        d["id"] = d["event_id"]
        d["type"] = d["event_type"]
        d["participant"] = d["participant_code"] or "GROUP"
        d["tool"] = d["tool_id"] or ""
        d["desc"] = d["description"] or ""
        d["followup"] = bool(d["requires_followup"])
        d["date"] = d["event_time"][:10] if d["event_time"] else ""
        d["time"] = d["event_time"][11:16] if d["event_time"] and len(d["event_time"]) > 11 else ""
        result.append(d)
    conn.close()
    return jsonify(result)


@app.route("/api/observations", methods=["POST"])
def api_create_observation():
    data = request.get_json(force=True)
    conn = get_conn()
    try:
        # Ensure a default pilot session exists
        ps = conn.execute("SELECT pilot_session_id FROM pilot_session LIMIT 1").fetchone()
        if not ps:
            conn.execute(
                "INSERT INTO pilot_session (cohort_code, session_date, facilitator_code, participants_invited, participants_present, participants_completed, internet_available, session_status) VALUES ('DEFAULT', date('now','utc'), 'SYS01', 0, 0, 0, 0, 'planned')"
            )
            conn.commit()
            ps = conn.execute("SELECT pilot_session_id FROM pilot_session LIMIT 1").fetchone()
        pid = ps["pilot_session_id"]
        conn.execute(
            """INSERT INTO observation_event
               (pilot_session_id, participant_code, event_time, event_type, tool_id, description, requires_followup)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                pid,
                data.get("participant", "").upper() or None,
                f"{data.get('date', '')} {data.get('time', '')}:00",
                data.get("type", "facilitator_note"),
                data.get("tool", "") or None,
                data.get("desc", ""),
                1 if data.get("followup") else 0,
            ),
        )
        conn.commit()
        return jsonify({"status": "saved"}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()


@app.route("/api/observations/<int:obs_id>", methods=["DELETE"])
def api_delete_observation(obs_id):
    conn = get_conn()
    conn.execute("DELETE FROM observation_event WHERE event_id = ?", (obs_id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "deleted"})


# ──────────────────────────────────────────────────────────────
# Compatibility tests
# ──────────────────────────────────────────────────────────────
@app.route("/api/tests", methods=["GET"])
def api_get_tests():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM compatibility_test ORDER BY test_date DESC").fetchall()
    result = []
    for r in rows:
        d = row_to_dict(r)
        d["id"] = d["test_id"]
        d["testCase"] = d["test_case"]
        d["device"] = d["device_id"]
        d["tool"] = d["tool_id"] or ""
        d["result"] = d["result"]
        d["notes"] = d["issue_description"] or d["notes"] or ""
        d["date"] = d["test_date"]
        result.append(d)
    conn.close()
    return jsonify(result)


@app.route("/api/tests", methods=["POST"])
def api_create_test():
    data = request.get_json(force=True)
    conn = get_conn()
    try:
        conn.execute(
            """INSERT INTO compatibility_test
               (test_case, device_id, tool_id, test_date, tester_code, internet_state, result, issue_description, notes)
               VALUES (?, ?, ?, ?, ?, 'disconnected', ?, ?, ?)""",
            (
                data.get("testCase", ""),
                data.get("device", ""),
                data.get("tool") or None,
                data.get("date", datetime.now(timezone.utc).strftime("%Y-%m-%d")),
                data.get("tester", "RES01"),
                data.get("result", "not_tested"),
                data.get("notes", ""),
                data.get("notes", ""),
            ),
        )
        conn.commit()
        return jsonify({"status": "saved"}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()


@app.route("/api/tests/<int:test_id>", methods=["DELETE"])
def api_delete_test(test_id):
    conn = get_conn()
    conn.execute("DELETE FROM compatibility_test WHERE test_id = ?", (test_id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "deleted"})



# ──────────────────────────────────────────────────────────────
# Change log
# ──────────────────────────────────────────────────────────────
@app.route("/api/changelog", methods=["GET"])
def api_get_changelog():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM change_log ORDER BY change_date DESC").fetchall()
    result = []
    for r in rows:
        d = row_to_dict(r)
        d["id"] = d["change_id"]
        d["date"] = d["change_date"][:10]
        d["phase"] = d["phase"]
        d["component"] = d["component"]
        d["type"] = d["change_type"]
        d["desc"] = d["description"]
        d["req"] = d["linked_requirement"] or ""
        d["raised"] = d["raised_by"] or ""
        d["approved"] = d["approved_by"] or ""
        result.append(d)
    conn.close()
    return jsonify(result)


@app.route("/api/changelog", methods=["POST"])
def api_create_changelog():
    data = request.get_json(force=True)
    conn = get_conn()
    conn.execute(
        """INSERT INTO change_log
           (phase, component, change_type, description, linked_requirement, raised_by, approved_by)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            data.get("phase", "plan"),
            data.get("component", ""),
            data.get("type", "add"),
            data.get("desc", ""),
            data.get("req", ""),
            data.get("raised", ""),
            data.get("approved", ""),
        ),
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "saved"}), 201


@app.route("/api/changelog/<int:cl_id>", methods=["DELETE"])
def api_delete_changelog(cl_id):
    conn = get_conn()
    conn.execute("DELETE FROM change_log WHERE change_id = ?", (cl_id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "deleted"})


# ──────────────────────────────────────────────────────────────
# Export log
# ──────────────────────────────────────────────────────────────
@app.route("/api/exportlog", methods=["GET"])
def api_get_exportlog():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM export_log ORDER BY export_date DESC").fetchall()
    result = []
    for r in rows:
        d = row_to_dict(r)
        d["id"] = d["export_id"]
        d["date"] = d["export_date"]
        d["type"] = d["export_type"]
        d["filename"] = d["file_name"] or ""
        d["count"] = d["record_count"] or 0
        d["auth"] = d["authorized_by"] or ""
        result.append(d)
    conn.close()
    return jsonify(result)


@app.route("/api/exportlog", methods=["POST"])
def api_create_exportlog():
    data = request.get_json(force=True)
    conn = get_conn()
    conn.execute(
        """INSERT INTO export_log
           (exported_by, export_type, record_count, file_name, is_deidentified, authorized_by, notes)
           VALUES (?, ?, ?, ?, 1, ?, ?)""",
        (
            data.get("auth", ""),
            data.get("type", ""),
            int(data.get("count", 0)),
            data.get("filename", ""),
            data.get("auth", ""),
            data.get("notes", ""),
        ),
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "saved"}), 201


# ──────────────────────────────────────────────────────────────
# CSV export
# ──────────────────────────────────────────────────────────────
@app.route("/api/export/<export_type>", methods=["GET"])
def api_export_csv(export_type):
    conn = get_conn()
    output = io.StringIO()
    writer = csv.writer(output)

    if export_type == "scores":
        writer.writerow([
            "participant_code", "assessment_type", "rubric_version", "session_date",
            "scored_by", "c1", "c2", "c3", "c4", "c5", "total", "is_complete", "missing_reason", "notes"
        ])
        rows = conn.execute("SELECT * FROM assessment_session ORDER BY session_date").fetchall()
        for r in rows:
            s = row_to_dict(r)
            crit = conn.execute(
                "SELECT criterion_number, score FROM rubric_score WHERE session_id = ? ORDER BY criterion_number",
                (s["session_id"],),
            ).fetchall()
            scores = {cr["criterion_number"]: cr["score"] for cr in crit}
            total = sum(scores.values())
            writer.writerow([
                s["participant_code"], s["assessment_type"], s["rubric_version"], s["session_date"],
                s["scored_by"], scores.get(1, ""), scores.get(2, ""), scores.get(3, ""),
                scores.get(4, ""), scores.get(5, ""), total, s["is_complete"],
                s["missing_reason"] or "", s["notes"] or ""
            ])
        filename = f"scores-{datetime.now(timezone.utc).strftime('%Y%m%d')}.csv"

    elif export_type == "participants":
        writer.writerow([
            "participant_code", "cohort_code", "grade_level", "consent_status",
            "assent_status", "enrolled_at", "withdrawn_at", "notes"
        ])
        rows = conn.execute("SELECT * FROM participant ORDER BY participant_code").fetchall()
        for r in rows:
            s = row_to_dict(r)
            writer.writerow([
                s["participant_code"], s["cohort_code"], s["grade_level"],
                s["consent_status"], s["assent_status"], s["enrolled_at"],
                s["withdrawn_at"] or "", s["notes"] or ""
            ])
        filename = f"participants-{datetime.now(timezone.utc).strftime('%Y%m%d')}.csv"

    elif export_type == "observations":
        writer.writerow([
            "date", "time", "event_type", "participant_code", "tool", "description", "requires_followup"
        ])
        rows = conn.execute("SELECT * FROM observation_event ORDER BY event_time DESC").fetchall()
        for r in rows:
            s = row_to_dict(r)
            writer.writerow([
                s["event_time"][:10] if s["event_time"] else "",
                s["event_time"][11:16] if s["event_time"] and len(s["event_time"]) > 11 else "",
                s["event_type"], s["participant_code"] or "", s["tool_id"] or "",
                s["description"] or "", s["requires_followup"]
            ])
        filename = f"observations-{datetime.now(timezone.utc).strftime('%Y%m%d')}.csv"

    elif export_type == "tests":
        writer.writerow(["test_case", "device_id", "tool_id", "result", "date", "notes"])
        rows = conn.execute("SELECT * FROM compatibility_test ORDER BY test_date DESC").fetchall()
        for r in rows:
            s = row_to_dict(r)
            writer.writerow([
                s["test_case"], s["device_id"], s["tool_id"] or "", s["result"],
                s["test_date"], s["notes"] or ""
            ])
        filename = f"compatibility-tests-{datetime.now(timezone.utc).strftime('%Y%m%d')}.csv"

    else:
        conn.close()
        return jsonify({"error": "Unknown export type"}), 400

    auth = request.args.get("auth", "RES01")
    count = len(output.getvalue().strip().split("\n")) - 1
    conn.execute(
        """INSERT INTO export_log
           (exported_by, export_type, record_count, file_name, is_deidentified, authorized_by, notes)
           VALUES (?, ?, ?, ?, 1, ?, ?)""",
        (auth, export_type, count, filename, auth, "CSV export via dashboard")
    )
    conn.commit()
    conn.close()

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# ──────────────────────────────────────────────────────────────
# Dashboard stats
# ──────────────────────────────────────────────────────────────
@app.route("/api/stats", methods=["GET"])
def api_stats():
    conn = get_conn()
    participants = conn.execute("SELECT * FROM participant").fetchall()
    scores = conn.execute("SELECT * FROM assessment_session").fetchall()
    tests = conn.execute("SELECT * FROM compatibility_test").fetchall()
    obs = conn.execute("SELECT * FROM observation_event").fetchall()

    baselines = [s for s in scores if s["assessment_type"] == "baseline"]
    endlines = [s for s in scores if s["assessment_type"] == "endline"]
    matched = [b for b in baselines if any(e["participant_code"] == b["participant_code"] for e in endlines)]
    consented = [p for p in participants if p["consent_status"] == "consented"]

    result = {
        "participants": len(participants),
        "consented": len(consented),
        "baselines": len(baselines),
        "endlines": len(endlines),
        "matched": len(matched),
        "tests_passed": len([t for t in tests if t["result"] == "pass"]),
        "tests_total": len(tests),
        "observations": len(obs),
    }
    conn.close()
    return jsonify(result)


# ──────────────────────────────────────────────────────────────
# Serve dashboard
# ──────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_file(os.path.join(DASHBOARD_DIR, "learning-home.html"))


@app.route("/facilitator")
def facilitator_centre():
    return send_file(os.path.join(DASHBOARD_DIR, "facilitator.html"))


@app.route("/research")
def research_dashboard():
    return send_file(os.path.join(DASHBOARD_DIR, "index.html"))

@app.route("/pilot-readiness")
def pilot_readiness():
    gates = ["Site permission and required approvals recorded", "Consent and assent process ready", "Grade 10–11 curriculum and textbook chapter mapping verified with site teachers", "Myanmar translations reviewed by a teacher", "Third-party tools permission, curriculum fit, device compatibility and offline availability checked", "Technical validation sequence passed on every pilot device configuration", "Facilitator dry run completed", "Backup and restore tested"]
    rows = "".join(f"<li><strong>OPEN</strong> — {gate}</li>" for gate in gates)
    return "<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Pilot readiness</title><main style='max-width:48rem;margin:2rem auto;font:16px system-ui'><h1>Pilot readiness</h1><p>Draft platform. Pilot is not authorised. No gate completion is recorded in this prototype.</p><ol>" + rows + "</ol><p>Only a researcher may record a gate after documentary evidence is reviewed. Do not recruit or run a learner pilot until all gates are complete.</p></main></html>"


@app.route("/projects/<project_id>")
def learner_project(project_id):
    """Serve a whitelisted learner project using the shared project template."""
    catalogue_path = os.path.join(BASE_DIR, "data-layer", "stem-projects.json")
    with open(catalogue_path, "r", encoding="utf-8") as source:
        catalogue = json.load(source)
    project = next((item for item in catalogue.get("projects", []) + catalogue.get("pilot_units", []) if item.get("id") == project_id), None)
    if project is None:
        return "Project not found", 404
    resource_path = os.path.join(BASE_DIR, "data-layer", "resource-catalogue.json")
    if os.path.isfile(resource_path):
        with open(resource_path, "r", encoding="utf-8") as source:
            resource_catalogue = json.load(source)
        project["resources"] = resource_catalogue.get("projects", {}).get(project_id, {}).get("resources", [])
    else:
        project["resources"] = []
    with open(os.path.join(BASE_DIR, "data-layer", "labs.json"), encoding="utf-8") as source:
        project["labs"] = json.load(source).get(project_id, [])
    template_path = os.path.join(DASHBOARD_DIR, "project-learning.html")
    with open(template_path, "r", encoding="utf-8") as source:
        template = source.read()
    return render_template_string(template, project=project)

@app.route("/tools/water-calculator")
def water_calculator():
    return redirect("/projects/smart-water-guardians#water-use")


@app.route("/resources/water-smart-module-draft")
def water_module_draft():
    return redirect("/projects/smart-water-guardians")


@app.route("/downloads/water-calculator-kolibri.zip")
def water_calculator_bundle():
    if not os.path.isfile(os.path.join(BASE_DIR, "artifacts", "offline-water-calculator-kolibri.zip")):
        return "Offline package not built yet. Use the native Water Lab.", 404
    return send_file(
        os.path.join(BASE_DIR, "artifacts", "offline-water-calculator-kolibri.zip"),
        as_attachment=True,
        download_name="offline-water-calculator-kolibri.zip",
        mimetype="application/zip",
    )


@app.route("/downloads/stem-myanmar-kolibri-home.zip")
def learning_home_bundle():
    if not os.path.isfile(os.path.join(BASE_DIR, "artifacts", "stem-myanmar-kolibri-home.zip")):
        return "Offline package not built yet. Use the local learner portal.", 404
    return send_file(
        os.path.join(BASE_DIR, "artifacts", "stem-myanmar-kolibri-home.zip"),
        as_attachment=True,
        download_name="stem-myanmar-kolibri-home.zip",
        mimetype="application/zip",
    )


# No broad filesystem-backed catch-all: product pages are explicit routes.


# ──────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Learner preview only. Research database is not opened or modified.")
    print("=" * 60)
    print(" MGT590 Offline-First STEM Platform — Backend")
    print("=" * 60)
    if config.MODE == "pilot":
        raise SystemExit("Pilot mode is disabled until readiness and ethics gates are verified.")
    app_port = config.PORT
    app_host = config.HOST
    print(f" Learner home: http://{app_host}:{app_port}")
    print(f" Research:    http://{app_host}:{app_port}/research (staff login required)")
    print(f" WARNING: learner routes are / and /tools/water-calculator; staff routes are /research and /api/*; bind={app_host}")
    print(f" Database:  {DB_PATH}")
    print(" Press Ctrl+C to stop")
    print("=" * 60)
    app.run(host=app_host, port=app_port, debug=False)

