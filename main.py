# main.py
import sys
from db import init_db
from auth import signup, login, hash_password
from models import *
from utils import compute_gpa_and_results, generate_report_card, export_all_students_csv
from tabulate import tabulate

def pause():
    input("\nPress Enter to continue...")

def admin_menu(user):
    while True:
        print("\n--- Admin Menu ---")
        print("1. Manage Students")
        print("2. Manage Subjects")
        print("3. Manage Users")
        print("4. View Reports")
        print("5. Export students to CSV")
        print("0. Logout")
        ch = input("Choose: ").strip()
        if ch == "1":
            manage_students()
        elif ch == "2":
            manage_subjects()
        elif ch == "3":
            manage_users()
        elif ch == "4":
            view_reports()
        elif ch == "5":
            path = input("Enter filename (e.g. students.csv): ").strip() or "students.csv"
            export_all_students_csv(path)
            print("Exported to", path)
            pause()
        elif ch == "0":
            break
        else:
            print("Invalid choice.")

def teacher_menu(user):
    while True:
        print("\n--- Teacher Menu ---")
        print("1. Add/Update Marks")
        print("2. View Student Report Card")
        print("3. List Students")
        print("0. Logout")
        ch = input("Choose: ").strip()
        if ch == "1":
            add_update_marks()
        elif ch == "2":
            view_student_report_card()
        elif ch == "3":
            list_students_cmd()
        elif ch == "0":
            break
        else:
            print("Invalid.")

def student_menu(user):
    # linked_student_id expected
    sid = user.get("linked_student_id")
    if not sid:
        print("No linked student record.")
        return
    while True:
        print("\n--- Student Menu ---")
        print("1. View My Report Card")
        print("0. Logout")
        ch = input("Choose: ").strip()
        if ch == "1":
            print(generate_report_card(sid))
            pause()
        elif ch == "0":
            break
        else:
            print("Invalid.")

# --- Admin functions
def manage_students():
    while True:
        print("\n--- Manage Students ---")
        print("1. Create student")
        print("2. List students")
        print("3. Update student")
        print("4. Delete student")
        print("0. Back")
        ch = input("Choose: ").strip()
        if ch == "1":
            roll = input("Roll no: ").strip()
            name = input("Name: ").strip()
            cls = input("Class: ").strip()
            sec = input("Section (optional): ").strip()
            create_student(roll, name, cls, sec)
            print("Student created.")
            pause()
        elif ch == "2":
            list_students_cmd()
        elif ch == "3":
            sid = int(input("Student ID: "))
            s = get_student_by_id(sid)
            if not s:
                print("Not found.")
                continue
            print("Leave empty to keep current.")
            roll = input(f"Roll [{s['roll_no']}]: ").strip() or s['roll_no']
            name = input(f"Name [{s['name']}]: ").strip() or s['name']
            cls = input(f"Class [{s['class']}]: ").strip() or s['class']
            sec = input(f"Section [{s.get('section','')}]: ").strip() or s.get('section')
            update_student(sid, roll_no=roll, name=name, class=cls, section=sec)
            print("Updated.")
            pause()
        elif ch == "4":
            sid = int(input("Student ID to delete: "))
            delete_student(sid)
            print("Deleted (if existed).")
            pause()
        elif ch == "0":
            break
        else:
            print("Invalid.")

def list_students_cmd():
    students = list_students()
    if not students:
        print("No students.")
        return
    table = [[s["id"], s["roll_no"], s["name"], s["class"], s.get("section","")] for s in students]
    print(tabulate(table, headers=["ID","Roll","Name","Class","Section"], tablefmt="grid"))
    pause()

def manage_subjects():
    while True:
        print("\n--- Manage Subjects ---")
        print("1. Create subject")
        print("2. List subjects")
        print("3. Update subject")
        print("4. Delete subject")
        print("0. Back")
        ch = input("Choose: ").strip()
        if ch == "1":
            code = input("Code (e.g. MATH101): ").strip()
            name = input("Name: ").strip()
            maxm = int(input("Max marks: ").strip())
            create_subject(code, name, maxm)
            print("Subject created.")
            pause()
        elif ch == "2":
            subs = list_subjects()
            table = [[s["id"], s["code"], s["name"], s["max_marks"]] for s in subs]
            print(tabulate(table, headers=["ID","Code","Name","Max"], tablefmt="grid"))
            pause()
        elif ch == "3":
            sid = int(input("Subject ID: "))
            s = get_subject_by_id(sid)
            if not s:
                print("Not found.")
                continue
            code = input(f"Code [{s['code']}]: ").strip() or s['code']
            name = input(f"Name [{s['name']}]: ").strip() or s['name']
            maxm = input(f"Max marks [{s['max_marks']}]: ").strip() or s['max_marks']
            update_subject(sid, code=code, name=name, max_marks=int(maxm))
            print("Updated.")
            pause()
        elif ch == "4":
            sid = int(input("Subject ID to delete: "))
            delete_subject(sid)
            print("Deleted if existed.")
            pause()
        elif ch == "0":
            break
        else:
            print("Invalid.")

def manage_users():
    while True:
        print("\n--- Manage Users ---")
        print("1. Signup user (create user)")
        print("2. List users")
        print("0. Back")
        ch = input("Choose: ").strip()
        if ch == "1":
            signup()
            pause()
        elif ch == "2":
            conn = __import__("db").get_connection()
            cur = conn.cursor()
            cur.execute("SELECT id, username, role, linked_student_id FROM users")
            rows = cur.fetchall()
            conn.close()
            table = [[r["id"], r["username"], r["role"], r["linked_student_id"]] for r in rows]
            print(tabulate(table, headers=["ID","Username","Role","Linked Student"], tablefmt="grid"))
            pause()
        elif ch == "0":
            break
        else:
            print("Invalid.")

def view_reports():
    while True:
        print("\n--- Reports ---")
        print("1. Student Report Card")
        print("2. List all marks")
        print("3. Top performers by GPA")
        print("0. Back")
        ch = input("Choose: ").strip()
        if ch == "1":
            view_student_report_card()
        elif ch == "2":
            all_marks = list_all_marks()
            if not all_marks:
                print("No marks.")
            else:
                table = [[m["roll_no"], m["student_name"], m["code"], m["subject_name"], m["marks_obtained"]] for m in all_marks]
                print(tabulate(table, headers=["Roll","Name","Sub Code","Subject","Marks"], tablefmt="grid"))
            pause()
        elif ch == "3":
            # compute GPA for all students
            students = list_students()
            rows=[]
            for s in students:
                res = compute_gpa_and_results(s["id"])
                rows.append([s["id"], s["roll_no"], s["name"], res["gpa"], res["percent"]])
            rows.sort(key=lambda r: (-r[3], -r[4]))  # sort by gpa, percent
            print(tabulate(rows, headers=["ID","Roll","Name","GPA","%"], tablefmt="grid"))
            pause()
        elif ch == "0":
            break
        else:
            print("Invalid.")

# --- Teacher functions
def add_update_marks():
    students = list_students()
    subjects = list_subjects()
    if not students or not subjects:
        print("Need students and subjects first.")
        return
    print("Students:")
    print(tabulate([[s["id"], s["roll_no"], s["name"]] for s in students], headers=["ID","Roll","Name"]))
    sid = int(input("Student ID: "))
    st = get_student_by_id(sid)
    if not st:
        print("Student not found.")
        return
    print("Subjects:")
    print(tabulate([[s["id"], s["code"], s["name"], s["max_marks"]] for s in subjects], headers=["ID","Code","Name","Max"]))
    subid = int(input("Subject ID: "))
    subj = get_subject_by_id(subid)
    if not subj:
        print("Subject not found.")
        return
    marks = float(input(f"Marks obtained (out of {subj['max_marks']}): "))
    add_or_update_mark(sid, subid, marks)
    print("Saved mark.")
    pause()

def view_student_report_card():
    sid = int(input("Enter Student ID: "))
    st = get_student_by_id(sid)
    if not st:
        print("Not found.")
        return
    txt = generate_report_card(sid)
    print("\n" + txt)
    # optionally save
    save = input("Save to file? (y/n): ").strip().lower()
    if save == "y":
        fname = input("Filename (report.txt): ").strip() or "report.txt"
        generate_report_card(sid, fname)
        print("Saved to", fname)
    pause()

# Entry point
def main():
    init_db()
    print("Welcome to Student Result Processing System (Terminal Edition)")
    # create default admin if none
    conn = __import__("db").get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) as cnt FROM users WHERE role='admin'")
    c = cur.fetchone()["cnt"]
    conn.close()
    if c == 0:
        print("No admin user found. Create admin account.")
        print("Please enter admin credentials.")
        from auth import hash_password
        username = input("Admin username: ").strip()
        import getpass
        pwd = getpass.getpass("Admin password: ")
        create_user(username, hash_password(pwd), "admin", None)
        print("Admin created.")

    while True:
        print("\nMain menu")
        print("1. Signup")
        print("2. Login")
        print("0. Exit")
        ch = input("Choose: ").strip()
        if ch == "1":
            signup()
        elif ch == "2":
            user = login()
            if not user:
                continue
            if user["role"] == "admin":
                admin_menu(user)
            elif user["role"] == "teacher":
                teacher_menu(user)
            elif user["role"] == "student":
                student_menu(user)
        elif ch == "0":
            print("Goodbye.")
            sys.exit(0)
        else:
            print("Invalid.")

if __name__ == "__main__":
    main()
