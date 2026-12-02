import sys

import db
from student import Student


def ask_int(prompt: str, default: int | None = None) -> int:
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            return default
        try:
            return int(raw)
        except ValueError:
            print("Invalid number, try again.")


def ask_float(prompt: str, default: float | None = None) -> float:
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            return default
        try:
            return float(raw)
        except ValueError:
            print("Invalid number, try again.")


def print_table(students: list[Student]) -> None:
    if not students:
        print("\nNo records found.")
        return

    headers = ["Roll No", "Name", "Age", "Course", "Marks", "Grade", "Email"]
    rows = [
        [s.roll_no, s.name, str(s.age), s.course, f"{s.marks:.2f}", s.grade, s.email or "-"]
        for s in students
    ]
    col_widths = [max(len(headers[i]), *(len(r[i]) for r in rows)) for i in range(len(headers))]

    def line_str(items: list[str]) -> str:
        return " | ".join(items[i].ljust(col_widths[i]) for i in range(len(items)))

    print()
    print(line_str(headers))
    print("-+-".join("-" * w for w in col_widths))
    for row in rows:
        print(line_str(row))


def add_new_student(db_path: str) -> None:
    roll = input("Roll number (e.g. CS101): ")
    name = input("Full name: ")
    age = ask_int("Age: ")
    course = input("Course: ")
    marks = ask_float("Marks (0-100): ")
    email = input("Email (press Enter to skip): ")

    try:
        student = Student(roll, name, age, course, marks, email)
        db.add_student(student, db_path)
        print(f"Saved {student.name} ({student.roll_no}) - Grade {student.grade}")
    except ValueError as err:
        print(f"Could not add student: {err}")


def view_students(db_path: str) -> None:
    sort_by = input("Sort by (roll / name / marks / course) [roll]: ").strip().lower() or "roll"
    try:
        students = db.get_all_students(sort_by=sort_by, db_path=db_path)
        print_table(students)
    except ValueError as err:
        print(err)


def find_students(db_path: str) -> None:
    keyword = input("Search roll no, name, or course: ").strip()
    if not keyword:
        print("Enter something to search.")
        return
    matches = db.search_students(keyword, db_path)
    print_table(matches)


def edit_student(db_path: str) -> None:
    roll = input("Roll number to update: ").strip()
    existing = db.get_student(roll, db_path)
    if not existing:
        print(f"No student found with roll number '{roll.upper()}'.")
        return

    print("Press Enter to keep the existing value.")
    name = input(f"Name [{existing.name}]: ").strip() or existing.name
    age = ask_int(f"Age [{existing.age}]: ", default=existing.age)
    course = input(f"Course [{existing.course}]: ").strip() or existing.course
    marks = ask_float(f"Marks [{existing.marks}]: ", default=existing.marks)
    email_input = input(f"Email [{existing.email or 'none'}]: ").strip()
    email = existing.email if email_input == "" else ("" if email_input == "-" else email_input)

    try:
        updated = Student(existing.roll_no, name, age, course, marks, email)
        db.update_student(updated, db_path)
        print(f"Updated {updated.roll_no} (Grade: {updated.grade}).")
    except ValueError as err:
        print(f"Update failed: {err}")


def remove_student(db_path: str) -> None:
    roll = input("Roll number to delete: ").strip()
    student = db.get_student(roll, db_path)
    if not student:
        print(f"No student found with roll number '{roll.upper()}'.")
        return

    ans = input(f"Delete {student.name} ({student.roll_no})? (y/n): ").strip().lower()
    if ans == "y":
        db.delete_student(student.roll_no, db_path)
        print("Record deleted.")
    else:
        print("Cancelled.")


def show_stats(db_path: str) -> None:
    stats = db.get_stats(db_path)
    if not stats:
        print("\nNo student records yet.")
        return

    toppers = ", ".join(f"{s.name} ({s.roll_no})" for s in stats["toppers"])
    print(f"\nTotal students : {stats['total']}")
    print(f"Average marks  : {stats['average']:.2f}")
    print(f"Highest marks  : {stats['highest']:.2f}")
    print(f"Lowest marks   : {stats['lowest']:.2f}")
    print(f"Topper(s)      : {toppers}")


def export_csv(db_path: str) -> None:
    filename = input("CSV filename [students.csv]: ").strip() or "students.csv"
    count = db.export_to_csv(filename, db_path)
    print(f"Exported {count} record(s) to {filename}")


def show_menu() -> None:
    print("\n--- Student Record Manager ---")
    print("1. Add student")
    print("2. View all students")
    print("3. Search students")
    print("4. Update student")
    print("5. Delete student")
    print("6. Class statistics")
    print("7. Export to CSV")
    print("8. Load sample data")
    print("0. Exit")


def run_cli(db_path: str = db.DB_FILE) -> None:
    db.init_db(db_path)

    while True:
        show_menu()
        try:
            choice = input("Choose an option: ").strip()
        except EOFError:
            break

        if choice == "1":
            add_new_student(db_path)
        elif choice == "2":
            view_students(db_path)
        elif choice == "3":
            find_students(db_path)
        elif choice == "4":
            edit_student(db_path)
        elif choice == "5":
            remove_student(db_path)
        elif choice == "6":
            show_stats(db_path)
        elif choice == "7":
            export_csv(db_path)
        elif choice == "8":
            count = db.add_sample_data(db_path)
            print(f"Loaded {count} sample record(s).")
        elif choice == "0":
            print("Bye!")
            break
        else:
            print("Pick a valid option (0-8).")


if __name__ == "__main__":
    database_path = sys.argv[1] if len(sys.argv) > 1 else db.DB_FILE
    run_cli(database_path)
