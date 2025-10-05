# auth.py
import hashlib
import getpass
from db import get_connection
from models import get_user_by_username, create_user, get_student_by_id

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def signup():
    print("\n--- Signup ---")
    username = input("Choose username: ").strip()
    while not username:
        username = input("Username cannot be empty. Choose username: ").strip()

    # choose role
    role = ""
    while role not in ("admin", "teacher", "student"):
        role = input("Role (admin/teacher/student): ").strip().lower()

    if get_user_by_username(username):
        print("Username already exists. Try login.")
        return None

    password = getpass.getpass("Password: ")
    password_confirm = getpass.getpass("Confirm Password: ")
    if password != password_confirm:
        print("Passwords do not match. Signup failed.")
        return None

    linked_student_id = None
    if role == "student":
        # link to student record or create a student record
        print("As a student, you must have a student record.")
        from models import create_student
        roll_no = input("Enter roll no to create/link: ").strip()
        name = input("Student name: ").strip()
        cls = input("Class (e.g. 10): ").strip()
        section = input("Section (optional): ").strip()
        student = create_student(roll_no, name, cls, section)
        linked_student_id = student["id"]

    user = create_user(username, hash_password(password), role, linked_student_id)
    print(f"Signup successful. You can now login as '{username}'.")
    return user

def login():
    print("\n--- Login ---")
    username = input("Username: ").strip()
    password = getpass.getpass("Password: ")
    user = get_user_by_username(username)
    if not user:
        print("User not found.")
        return None
    if user["password_hash"] != hash_password(password):
        print("Incorrect password.")
        return None
    print(f"Login successful. Welcome {username} ({user['role']})")
    return user
