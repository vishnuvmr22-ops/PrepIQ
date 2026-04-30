"""
utils/database.py — SQLite persistence layer
All data saved in prepiq.db (created automatically)
"""
import sqlite3
import json
import streamlit as st
from datetime import datetime, timedelta

import os
DB = os.path.join(os.path.dirname(os.path.dirname(__file__)), "prepiq.db")

def _conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    c = _conn()
    cur = c.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            date      TEXT, topic TEXT,
            total     INTEGER, correct INTEGER, score_pct INTEGER,
            time_limit INTEGER, status TEXT
        )""")
    # Migration for existing DB
    try:
        cur.execute("ALTER TABLE sessions ADD COLUMN time_limit INTEGER")
        cur.execute("ALTER TABLE sessions ADD COLUMN status TEXT")
    except sqlite3.OperationalError:
        pass
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id  INTEGER,
            question    TEXT, q_type TEXT, difficulty TEXT,
            answer      TEXT, user_answer TEXT, is_correct INTEGER,
            FOREIGN KEY(session_id) REFERENCES sessions(id)
        )""")
    cur.execute("""
        CREATE TABLE IF NOT EXISTS review_queue (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            question    TEXT UNIQUE,
            q_type      TEXT, difficulty TEXT,
            options     TEXT, answer TEXT, explanation TEXT,
            miss_count  INTEGER DEFAULT 1,
            next_review TEXT, topic TEXT,
            last_user_answer TEXT
        )""")
    # Add column if not exists (for existing databases)
    try:
        cur.execute("ALTER TABLE review_queue ADD COLUMN last_user_answer TEXT")
    except sqlite3.OperationalError:
        pass # Already exists
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )""")
    c.commit()
    c.close()

def save_session(topic, questions, answered, time_limit=0, status="Completed"):
    c = _conn()
    cur = c.cursor()
    correct = sum(1 for a in answered.values() if a.get("correct") is True)
    total   = len(questions)
    pct     = round(correct / total * 100) if total else 0
    date    = datetime.now().strftime("%d %b %Y, %I:%M %p")
    cur.execute(
        "INSERT INTO sessions(date,topic,total,correct,score_pct,time_limit,status) VALUES(?,?,?,?,?,?,?)",
        (date, topic[:120], total, correct, pct, time_limit, status))
    sid = cur.lastrowid
    for q in questions:
        ans = answered.get(str(q["id"]), {})
        ic  = 1 if ans.get("correct") is True else (0 if ans.get("correct") is False else None)
        cur.execute(
            "INSERT INTO questions(session_id,question,q_type,difficulty,answer,user_answer,is_correct)"
            " VALUES(?,?,?,?,?,?,?)",
            (sid, q["question"], q["type"], q["difficulty"],
             q["answer"], ans.get("selected", ""), ic))
        if ans.get("correct") is False:
            _queue(cur, q, topic, ans.get("selected", ""))
    c.commit()
    c.close()
    return sid

def _queue(cur, q, topic, user_ans=""):
    row = cur.execute(
        "SELECT id,miss_count FROM review_queue WHERE question=?", (q["question"],)
    ).fetchone()
    if row:
        mc   = row["miss_count"] + 1
        days = [1, 3, 7, 14, 30][min(mc - 1, 4)]
        nr   = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")
        cur.execute("UPDATE review_queue SET miss_count=?,next_review=?,last_user_answer=? WHERE id=?",
                    (mc, nr, user_ans, row["id"]))
    else:
        nr = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        cur.execute(
            "INSERT OR IGNORE INTO review_queue"
            "(question,q_type,difficulty,options,answer,explanation,next_review,topic,last_user_answer)"
            " VALUES(?,?,?,?,?,?,?,?,?)",
            (q["question"], q["type"], q["difficulty"],
             json.dumps(q.get("options")), q["answer"],
             q.get("explanation", ""), nr, topic[:120], user_ans))

@st.cache_data(ttl=60)
def get_all_sessions() -> list:
    """
    Fetches all historical study sessions. Cached for 60s.
    """
    c = _conn()
    rows = c.execute("SELECT * FROM sessions ORDER BY id DESC").fetchall()
    c.close()
    return [dict(r) for r in rows]

def get_session_questions(sid):
    c = _conn()
    rows = c.execute("SELECT * FROM questions WHERE session_id=?", (sid,)).fetchall()
    c.close()
    return [dict(r) for r in rows]

def get_due_reviews():
    today = datetime.now().strftime("%Y-%m-%d")
    c = _conn()
    rows = c.execute(
        "SELECT * FROM review_queue WHERE next_review<=? ORDER BY next_review", (today,)
    ).fetchall()
    c.close()
    out = []
    for r in rows:
        d = dict(r)
        d["options"] = json.loads(d["options"]) if d["options"] else None
        out.append(d)
    return out

def get_all_reviews():
    c = _conn()
    rows = c.execute("SELECT * FROM review_queue ORDER BY next_review").fetchall()
    c.close()
    out = []
    for r in rows:
        d = dict(r)
        d["options"] = json.loads(d["options"]) if d["options"] else None
        out.append(d)
    return out

def remove_review(question_text):
    c = _conn()
    c.execute("DELETE FROM review_queue WHERE question=?", (question_text,))
    c.commit()
    c.close()

@st.cache_data(ttl=60)
def get_progress_data() -> dict:
    """
    Aggregates session data for mastery analytics. Cached for 60s.
    """
    c = _conn()
    rows = c.execute(
        "SELECT date,topic,score_pct,correct,total FROM sessions ORDER BY id"
    ).fetchall()
    c.close()
    return {
        "dates":   [r["date"] for r in rows],
        "scores":  [r["score_pct"] for r in rows],
        "topics":  [r["topic"][:25] for r in rows],
        "correct": [r["correct"] for r in rows],
        "totals":  [r["total"] for r in rows],
    }

@st.cache_data(ttl=60)
def get_stats() -> dict:
    """
    Calculates aggregate mastery statistics for the sidebar. Cached for 60s.
    """
    c = _conn()
    sessions = c.execute(
        "SELECT COUNT(*),SUM(correct),SUM(total) FROM sessions"
    ).fetchone()
    due = c.execute(
        "SELECT COUNT(*) FROM review_queue WHERE next_review<=?",
        (datetime.now().strftime("%Y-%m-%d"),)
    ).fetchone()[0]
    c.close()
    count = sessions[0] or 0
    cor   = sessions[1] or 0
    tot   = sessions[2] or 0
    avg   = round(cor / tot * 100) if tot else 0
    return {"sessions": count, "avg_score": avg, "due_reviews": due, "total_answered": tot}

def get_setting(key, default=None):
    c = _conn()
    res = c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    c.close()
    return res["value"] if res else default

def set_setting(key, value):
    c = _conn()
    c.execute("INSERT OR REPLACE INTO settings(key, value) VALUES(?,?)", (key, str(value)))
    c.commit()
    c.close()