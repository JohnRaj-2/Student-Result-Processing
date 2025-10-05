# utils.py
from typing import List, Dict, Tuple
import csv
from models import get_marks_for_student, get_student_by_id, list_subjects

def compute_grade_and_points(marks: float, max_marks: float) -> Tuple[str, float]:
    if max_marks <= 0:
        return ("N/A", 0.0)
    percent = (marks / max_marks) * 100
    # grading scale (customize as needed)
    if percent >= 90:
        return ("A+", 10.0)
    elif percent >= 80:
        return ("A", 9.0)
    elif percent >= 70:
        return ("B+", 8.0)
    elif percent >= 60:
        return ("B", 7.0)
    elif percent >= 50:
        return ("C", 6.0)
    elif percent >= 40:
        return ("D", 5.0)
    else:
        return ("F", 0.0)

def compute_gpa_and_results(student_id:int):
    marks = get_marks_for_student(student_id)
    if not marks:
        return {
            "total_obtained": 0,
            "total_max": 0,
            "percent": 0,
            "gpa": 0,
            "details": []
        }
    total_obtained = 0
    total_max = 0
    total_points = 0
    subject_count = 0
    details = []
    for m in marks:
        g, pts = compute_grade_and_points(m["marks_obtained"], m["max_marks"])
        details.append({
            "subject": m["subject_name"],
            "code": m["code"],
            "marks_obtained": m["marks_obtained"],
            "max_marks": m["max_marks"],
            "grade": g,
            "points": pts
        })
        total_obtained += m["marks_obtained"]
        total_max += m["max_marks"]
        total_points += pts
        subject_count += 1

    gpa = round(total_points / subject_count, 2) if subject_count else 0.0
    percent = round((total_obtained / total_max) * 100, 2) if total_max else 0.0
    return {
        "total_obtained": total_obtained,
        "total_max": total_max,
        "percent": percent,
        "gpa": gpa,
        "details": details
    }

def generate_report_card(student_id:int, filename: str = None):
    student = get_student_by_id(student_id)
    res = compute_gpa_and_results(student_id)
    lines = []
    lines.append(f"Report Card for {student['name']} (Roll: {student['roll_no']})")
    lines.append(f"Class: {student['class']} Section: {student.get('section','')}")
    lines.append("-"*40)
    lines.append(f"{'Code':6} {'Subject':20} {'Marks':>6}/{ 'Max':>4} {'Grade':>6} {'Points':>6}")
    for d in res["details"]:
        lines.append(f"{d['code']:6} {d['subject'][:20]:20} {d['marks_obtained']:6}/{d['max_marks']:4} {d['grade']:>6} {d['points']:6}")
    lines.append("-"*40)
    lines.append(f"Total: {res['total_obtained']} / {res['total_max']}")
    lines.append(f"Percentage: {res['percent']}%")
    lines.append(f"GPA: {res['gpa']}")
    text = "\n".join(lines)
    if filename:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(text)
    return text

def export_all_students_csv(filepath: str):
    from models import list_students
    students = list_students()
    import csv
    with open(filepath, "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["roll_no","name","class","section"])
        for s in students:
            writer.writerow([s["roll_no"], s["name"], s["class"], s.get("section","")])
    return filepath
