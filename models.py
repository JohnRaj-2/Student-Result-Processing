# models.py
from db import get_connection
from typing import Optional, List, Dict

# USERS
def create_user(username: str, password_hash: str, role: str, linked_student_id: Optional[int]=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO users (username, password_hash, role, linked_student_id) VALUES (?, ?, ?, ?)",
                (username, password_hash, role, linked_student_id))
    conn.commit()
    uid = cur.lastrowid
    conn.close()
    return get_user_by_id(uid)

def get_user_by_username(username: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def get_user_by_id(uid: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (uid,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

# STUDENTS
def create_student(roll_no: str, name: str, cls: str, section: str = None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO students (roll_no, name, class, section) VALUES (?, ?, ?, ?)",
                (roll_no, name, cls, section))
    conn.commit()
    sid = cur.lastrowid
    conn.close()
    return get_student_by_id(sid)

def get_student_by_id(sid: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM students WHERE id = ?", (sid,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def get_student_by_roll(roll_no: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM students WHERE roll_no = ?", (roll_no,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def list_students():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM students ORDER BY class, section, roll_no")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def update_student(sid:int, **fields):
    allowed = ["roll_no","name","class","section"]
    sets = []
    vals = []
    for k,v in fields.items():
        if k in allowed:
            sets.append(f"{k}=?")
            vals.append(v)
    if not sets:
        return get_student_by_id(sid)
    vals.append(sid)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"UPDATE students SET {', '.join(sets)} WHERE id = ?", vals)
    conn.commit()
    conn.close()
    return get_student_by_id(sid)

def delete_student(sid:int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM students WHERE id = ?", (sid,))
    conn.commit()
    conn.close()

# SUBJECTS
def create_subject(code: str, name: str, max_marks: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO subjects (code, name, max_marks) VALUES (?, ?, ?)", (code, name, max_marks))
    conn.commit()
    sid = cur.lastrowid
    conn.close()
    return get_subject_by_id(sid)

def get_subject_by_id(sid:int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM subjects WHERE id = ?", (sid,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def get_subject_by_code(code:str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM subjects WHERE code = ?", (code,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def list_subjects():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM subjects ORDER BY code")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def update_subject(sid:int, **fields):
    allowed = ["code","name","max_marks"]
    sets=[]
    vals=[]
    for k,v in fields.items():
        if k in allowed:
            sets.append(f"{k}=?")
            vals.append(v)
    if not sets:
        return get_subject_by_id(sid)
    vals.append(sid)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"UPDATE subjects SET {', '.join(sets)} WHERE id = ?", vals)
    conn.commit()
    conn.close()
    return get_subject_by_id(sid)

def delete_subject(sid:int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM subjects WHERE id = ?", (sid,))
    conn.commit()
    conn.close()

# MARKS
def add_or_update_mark(student_id:int, subject_id:int, marks: float):
    conn = get_connection()
    cur = conn.cursor()
    # upsert style
    cur.execute("SELECT id FROM marks WHERE student_id=? AND subject_id=?", (student_id, subject_id))
    row = cur.fetchone()
    if row:
        cur.execute("UPDATE marks SET marks_obtained=? WHERE id=?", (marks, row["id"]))
    else:
        cur.execute("INSERT INTO marks (student_id, subject_id, marks_obtained) VALUES (?, ?, ?)",
                    (student_id, subject_id, marks))
    conn.commit()
    conn.close()

def get_marks_for_student(student_id:int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    SELECT m.id, s.code, s.name as subject_name, s.max_marks, m.marks_obtained
    FROM marks m JOIN subjects s ON m.subject_id = s.id
    WHERE m.student_id = ?
    ORDER BY s.code
    """, (student_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def list_all_marks():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    SELECT st.roll_no, st.name as student_name, sub.code, sub.name as subject_name, m.marks_obtained
    FROM marks m
    JOIN students st ON m.student_id = st.id
    JOIN subjects sub ON m.subject_id = sub.id
    ORDER BY st.class, st.section, st.roll_no
    """)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def delete_mark(mark_id:int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM marks WHERE id = ?", (mark_id,))
    conn.commit()
    conn.close()
