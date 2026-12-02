"""SQLite learning records reconstructed from the released bytecode.

This is not a verbatim recovery of the original source file.
"""
import hashlib
import json
import os
import sqlite3
import sys
from contextlib import closing
from datetime import datetime
from typing import Any, List

from utils.resource_path import get_user_data_dir

DB_DIR = str(get_user_data_dir())
DB_PATH = os.path.join(DB_DIR, 'uav_learning.db')


def get_connection() -> sqlite3.Connection:
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA journal_mode=WAL')
    return conn


def init_database():
    with closing(get_connection()) as conn:
        conn.executescript('''
        CREATE TABLE IF NOT EXISTS schema_info (
            version INTEGER PRIMARY KEY,
            created_at TEXT
        );

        CREATE TABLE IF NOT EXISTS practice_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            question_id TEXT,
            question_type TEXT,
            knowledge_type TEXT,
            difficulty TEXT,
            is_correct INTEGER,
            user_answer TEXT,
            correct_answer TEXT,
            duration REAL
        );

        CREATE TABLE IF NOT EXISTS exam_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            question_count INTEGER,
            correct_count INTEGER,
            wrong_count INTEGER,
            score REAL,
            accuracy REAL,
            duration REAL
        );

        CREATE TABLE IF NOT EXISTS exam_details (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_id INTEGER,
            question_data TEXT,
            user_answer TEXT,
            correct_answer TEXT,
            is_correct INTEGER,
            knowledge_type TEXT,
            difficulty TEXT,
            explanation TEXT,
            FOREIGN KEY (exam_id) REFERENCES exam_records(id)
        );

        CREATE TABLE IF NOT EXISTS wrong_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_key TEXT UNIQUE,
            question_data TEXT,
            user_answer TEXT,
            correct_answer TEXT,
            explanation TEXT,
            knowledge_type TEXT,
            difficulty TEXT,
            wrong_count INTEGER DEFAULT 1,
            last_wrong_time TEXT,
            mastered INTEGER DEFAULT 0
        );

        CREATE INDEX IF NOT EXISTS idx_wrong_kt ON wrong_questions(knowledge_type);
        CREATE INDEX IF NOT EXISTS idx_wrong_mastered ON wrong_questions(mastered);
        CREATE INDEX IF NOT EXISTS idx_practice_kt ON practice_records(knowledge_type);
    ''')
        if conn.execute('SELECT COUNT(*) FROM schema_info').fetchone()[0] == 0:
            conn.execute('INSERT INTO schema_info VALUES (1, ?)', (datetime.now().isoformat(),))
        conn.commit()


def _safe_db(op, desc='DB operation'):
    try:
        op()
    except Exception as e:
        print(f'[WARN] {desc} failed: {e}', file=sys.stderr)


def save_practice(q: Any, user_answer: Any, is_correct: bool, duration: float = 0):
    def do():
        with closing(get_connection()) as conn:
            conn.execute('''INSERT INTO practice_records
                (timestamp, question_id, question_type, knowledge_type, difficulty, is_correct, user_answer, correct_answer, duration)
                VALUES (?,?,?,?,?,?,?,?,?)''',
                         (datetime.now().isoformat(), q.id, q.question_type.value, q.knowledge_type.value,
                          q.difficulty, int(is_correct), str(user_answer), str(q.correct_answer), duration))
            conn.commit()
    _safe_db(do, 'save_practice')


def get_practice_stats() -> dict:
    with closing(get_connection()) as conn:
        total = conn.execute('SELECT COUNT(*) FROM practice_records').fetchone()[0]
        correct = conn.execute('SELECT COUNT(*) FROM practice_records WHERE is_correct=1').fetchone()[0]
    return {'total': total, 'correct': correct, 'accuracy': round(correct / total * 100, 1) if total > 0 else 0}


def get_recent_practice(limit=10) -> List[dict]:
    with closing(get_connection()) as conn:
        rows = conn.execute('SELECT * FROM practice_records ORDER BY id DESC LIMIT ?', (limit,)).fetchall()
    return [dict(r) for r in rows]


def save_exam(total: int, correct: int, wrong: int, accuracy: float, duration: float, details: List[dict]) -> int:
    with closing(get_connection()) as conn:
        try:
            cur = conn.execute('''INSERT INTO exam_records (timestamp, question_count, correct_count, wrong_count, score, accuracy, duration)
                VALUES (?,?,?,?,?,?,?)''', (datetime.now().isoformat(), total, correct, wrong, correct, accuracy, duration))
            exam_id = cur.lastrowid
            for d in details:
                q = d['question']
                conn.execute('''INSERT INTO exam_details (exam_id, question_data, user_answer, correct_answer, is_correct, knowledge_type, difficulty, explanation)
                    VALUES (?,?,?,?,?,?,?,?)''', (exam_id, json.dumps(q.to_dict(), ensure_ascii=False),
                    str(d.get('user_answer', '')), str(q.correct_answer), int(d.get('is_correct', False)),
                    q.knowledge_type.value, q.difficulty, q.explanation))
            conn.commit()
            return exam_id
        except Exception:
            conn.rollback()
            raise


def get_exam_records(limit=10) -> List[dict]:
    with closing(get_connection()) as conn:
        rows = conn.execute('SELECT * FROM exam_records ORDER BY id DESC LIMIT ?', (limit,)).fetchall()
    return [dict(r) for r in rows]


def get_exam_count() -> int:
    with closing(get_connection()) as conn:
        count = conn.execute('SELECT COUNT(*) FROM exam_records').fetchone()[0]
    return count


def _question_key(q: Any) -> str:
    if hasattr(q, 'params') and q.params:
        normalized = json.dumps(q.params, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
        digest = hashlib.sha256(normalized.encode('utf-8')).hexdigest()
        return f'{q.knowledge_type.value}_{q.question_type.value}_{digest}'
    return q.id


def save_wrong_question(q: Any, user_answer: Any):
    key = _question_key(q)
    with closing(get_connection()) as conn:
        try:
            existing = conn.execute('SELECT id, wrong_count FROM wrong_questions WHERE question_key=?', (key,)).fetchone()
            if existing:
                conn.execute('''UPDATE wrong_questions SET wrong_count=?, last_wrong_time=?,
                             user_answer=?, mastered=0 WHERE id=?''',
                             (existing['wrong_count'] + 1, datetime.now().isoformat(), str(user_answer), existing['id']))
            else:
                conn.execute('''INSERT INTO wrong_questions (question_key, question_data, user_answer, correct_answer, explanation, knowledge_type, difficulty, wrong_count, last_wrong_time)
                    VALUES (?,?,?,?,?,?,?,1,?)''', (key, json.dumps(q.to_dict(), ensure_ascii=False), str(user_answer),
                    str(q.correct_answer), q.explanation, q.knowledge_type.value, q.difficulty, datetime.now().isoformat()))
            conn.commit()
        except Exception:
            conn.rollback()
            raise


def get_wrong_questions(kt: str = None, difficulty: str = None) -> List[dict]:
    with closing(get_connection()) as conn:
        sql = 'SELECT * FROM wrong_questions WHERE mastered=0'
        params = []
        if kt:
            sql += ' AND knowledge_type=?'
            params.append(kt)
        if difficulty:
            sql += ' AND difficulty=?'
            params.append(difficulty)
        sql += ' ORDER BY last_wrong_time DESC'
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def mark_mastered(question_id: int):
    with closing(get_connection()) as conn:
        try:
            conn.execute('UPDATE wrong_questions SET mastered=1 WHERE id=?', (question_id,))
            conn.commit()
        except Exception:
            conn.rollback()
            raise


def get_wrong_count() -> int:
    with closing(get_connection()) as conn:
        count = conn.execute('SELECT COUNT(*) FROM wrong_questions WHERE mastered=0').fetchone()[0]
    return count


try:
    init_database()
except Exception as e:
    print(f'[WARN] Database init failed (non-fatal): {e}', file=sys.stderr)
