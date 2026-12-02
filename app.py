import csv
import io
import os
from flask import Flask, Response, jsonify, render_template, request

import db
from student import Student

app = Flask(__name__)
app.config["DB_PATH"] = os.environ.get("STUDENT_DB", db.DB_FILE)


def get_db_path() -> str:
    path = app.config["DB_PATH"]
    db.init_db(path)
    return path


def student_to_dict(s: Student) -> dict:
    return {
        "roll_no": s.roll_no,
        "name": s.name,
        "age": s.age,
        "course": s.course,
        "marks": s.marks,
        "grade": s.grade,
        "email": s.email,
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/students", methods=["GET"])
def list_students():
    db_path = get_db_path()
    query = request.args.get("q", "").strip()
    sort_by = request.args.get("sort", "roll").strip().lower() or "roll"

    try:
        if query:
            students = db.search_students(query, db_path)
            if sort_by == "name":
                students.sort(key=lambda s: s.name.lower())
            elif sort_by == "marks":
                students.sort(key=lambda s: s.marks, reverse=True)
            elif sort_by == "course":
                students.sort(key=lambda s: (s.course.lower(), s.roll_no))
        else:
            students = db.get_all_students(sort_by=sort_by, db_path=db_path)
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    stats = db.get_stats(db_path)
    if stats:
        stats_data = {
            "total": stats["total"],
            "average": stats["average"],
            "highest": stats["highest"],
            "lowest": stats["lowest"],
            "toppers": [student_to_dict(s) for s in stats["toppers"]],
        }
    else:
        stats_data = {
            "total": 0,
            "average": 0,
            "highest": 0,
            "lowest": 0,
            "toppers": [],
        }

    return jsonify({
        "students": [student_to_dict(s) for s in students],
        "stats": stats_data,
    })


@app.route("/api/students", methods=["POST"])
def create_student():
    db_path = get_db_path()
    data = request.get_json(silent=True) or {}

    try:
        age = int(data.get("age", 0))
        marks = float(data.get("marks", -1))
    except (TypeError, ValueError):
        return jsonify({"error": "Age and marks must be valid numbers."}), 400

    try:
        student = Student(
            roll_no=str(data.get("roll_no", "")),
            name=str(data.get("name", "")),
            age=age,
            course=str(data.get("course", "")),
            marks=marks,
            email=str(data.get("email", "")),
        )
        db.add_student(student, db_path)
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    return jsonify({"student": student_to_dict(student)}), 201


@app.route("/api/students/<roll_no>", methods=["PUT"])
def edit_student(roll_no: str):
    db_path = get_db_path()
    existing = db.get_student(roll_no, db_path)
    if not existing:
        return jsonify({"error": f"Student '{roll_no.upper()}' not found."}), 404

    data = request.get_json(silent=True) or {}
    try:
        age = int(data.get("age", existing.age))
        marks = float(data.get("marks", existing.marks))
    except (TypeError, ValueError):
        return jsonify({"error": "Age and marks must be valid numbers."}), 400

    try:
        updated = Student(
            roll_no=existing.roll_no,
            name=str(data.get("name", existing.name)),
            age=age,
            course=str(data.get("course", existing.course)),
            marks=marks,
            email=str(data.get("email", existing.email)),
        )
        db.update_student(updated, db_path)
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    return jsonify({"student": student_to_dict(updated)})


@app.route("/api/students/<roll_no>", methods=["DELETE"])
def remove_student(roll_no: str):
    db_path = get_db_path()
    deleted = db.delete_student(roll_no, db_path)
    if not deleted:
        return jsonify({"error": f"Student '{roll_no.upper()}' not found."}), 404
    return jsonify({"deleted": roll_no.strip().upper()})


@app.route("/api/sample", methods=["POST"])
def load_sample_data():
    db_path = get_db_path()
    added = db.add_sample_data(db_path)
    return jsonify({"added": added})


@app.route("/api/export", methods=["GET"])
def export_csv():
    db_path = get_db_path()
    students = db.get_all_students(sort_by="roll", db_path=db_path)

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Roll No", "Name", "Age", "Course", "Marks", "Grade", "Email"])
    for s in students:
        writer.writerow([s.roll_no, s.name, s.age, s.course, s.marks, s.grade, s.email])

    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=students.csv"},
    )


if __name__ == "__main__":
    db.init_db(app.config["DB_PATH"])
    app.run(debug=True, port=5000)
