import csv
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import app as web_app
import db
import main
from student import Student, get_grade


class TestStudentModel(unittest.TestCase):
    def test_grade_calculation(self):
        self.assertEqual(get_grade(95), "A+")
        self.assertEqual(get_grade(80), "A")
        self.assertEqual(get_grade(72), "B")
        self.assertEqual(get_grade(65), "C")
        self.assertEqual(get_grade(50), "D")
        self.assertEqual(get_grade(35), "F")

    def test_cleanup_and_validation(self):
        s = Student(" cs101 ", "  Aarav   Sharma ", 20, " Computer  Science ", 88.456, " aarav@college.edu ")
        self.assertEqual(s.roll_no, "CS101")
        self.assertEqual(s.name, "Aarav Sharma")
        self.assertEqual(s.course, "Computer Science")
        self.assertEqual(s.marks, 88.46)
        self.assertEqual(s.grade, "A")

        with self.assertRaises(ValueError):
            Student("", "Test", 20, "CS", 80)
        with self.assertRaises(ValueError):
            Student("CS1", "Test", 3, "CS", 80)
        with self.assertRaises(ValueError):
            Student("CS1", "Test", 20, "CS", 105)
        with self.assertRaises(ValueError):
            Student("CS1", "Test", 20, "CS", 80, "bad-email")


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "test.db")
        db.init_db(self.db_path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_crud_operations(self):
        s1 = Student("CS101", "Aarav Sharma", 20, "CS", 85.0, "aarav@college.edu")
        db.add_student(s1, self.db_path)

        got = db.get_student("cs101", self.db_path)
        self.assertIsNotNone(got)
        self.assertEqual(got.name, "Aarav Sharma")

        with self.assertRaises(ValueError):
            db.add_student(s1, self.db_path)

        updated = Student("CS101", "Aarav Sharma", 21, "AI", 92.0, "aarav@college.edu")
        self.assertTrue(db.update_student(updated, self.db_path))
        self.assertEqual(db.get_student("CS101", self.db_path).grade, "A+")

        self.assertTrue(db.delete_student("CS101", self.db_path))
        self.assertIsNone(db.get_student("CS101", self.db_path))

    def test_search_stats_and_csv(self):
        for s in [
            Student("CS101", "Aarav Sharma", 20, "Computer Science", 91.5, "aarav@college.edu"),
            Student("CS102", "Priya Nair", 21, "Computer Science", 86.0, "priya@college.edu"),
            Student("EC201", "Rohan Verma", 20, "Electronics", 74.5, "rohan@college.edu"),
            Student("ME301", "Ananya Iyer", 22, "Mechanical", 88.0, "ananya@college.edu"),
            Student("CS103", "Kabir Patel", 19, "Computer Science", 62.0, "kabir@college.edu"),
        ]:
            db.add_student(s, self.db_path)

        by_marks = db.get_all_students("marks", self.db_path)
        self.assertEqual(by_marks[0].roll_no, "CS101")
        self.assertEqual(len(db.search_students("computer", self.db_path)), 3)

        stats = db.get_stats(self.db_path)
        self.assertEqual(stats["total"], 5)
        self.assertEqual(stats["highest"], 91.5)

        csv_file = os.path.join(self.tmp.name, "export.csv")
        count = db.export_to_csv(csv_file, self.db_path)
        self.assertEqual(count, 5)
        with open(csv_file, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        self.assertEqual(len(rows), 6)


class TestCLI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "cli.db")

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_view_and_exit(self):
        fake_inputs = ["1", "CS200", "Meera Joshi", "21", "Data Science", "89.5", "", "2", "roll", "0"]
        buf = io.StringIO()
        with patch("builtins.input", side_effect=fake_inputs), redirect_stdout(buf):
            main.run_cli(self.db_path)

        output = buf.getvalue()
        self.assertIn("Saved Meera Joshi (CS200) - Grade A", output)
        self.assertIn("Meera Joshi", output)
        self.assertIn("Bye!", output)


class TestWebAPI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "web.db")
        web_app.app.config["DB_PATH"] = self.db_path
        web_app.app.config["TESTING"] = True
        self.client = web_app.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_index_and_crud_endpoints(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn(b"Student Record Manager", home.data)

        with self.client.get("/static/style.css") as css:
            self.assertEqual(css.status_code, 200)
        with self.client.get("/static/app.js") as js:
            self.assertEqual(js.status_code, 200)

        created = self.client.post(
            "/api/students",
            json={
                "roll_no": "cs500",
                "name": "Neha Kapoor",
                "age": 20,
                "course": "Computer Science",
                "marks": 93.5,
                "email": "neha@college.edu",
            },
        )
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.get_json()["student"]["grade"], "A+")

        listed = self.client.get("/api/students?sort=marks")
        self.assertEqual(listed.status_code, 200)
        payload = listed.get_json()
        self.assertEqual(len(payload["students"]), 1)
        self.assertEqual(payload["stats"]["highest"], 93.5)

        updated = self.client.put("/api/students/CS500", json={"marks": 76.0})
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["student"]["grade"], "B")

        exported = self.client.get("/api/export")
        self.assertEqual(exported.status_code, 200)
        self.assertIn(b"CS500", exported.data)

        deleted = self.client.delete("/api/students/CS500")
        self.assertEqual(deleted.status_code, 200)

        after = self.client.get("/api/students")
        self.assertEqual(after.get_json()["stats"]["total"], 0)


if __name__ == "__main__":
    unittest.main()
