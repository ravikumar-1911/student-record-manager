from dataclasses import dataclass


def get_grade(marks: float) -> str:
    if marks >= 90:
        return "A+"
    if marks >= 80:
        return "A"
    if marks >= 70:
        return "B"
    if marks >= 60:
        return "C"
    if marks >= 50:
        return "D"
    return "F"


@dataclass
class Student:
    roll_no: str
    name: str
    age: int
    course: str
    marks: float
    email: str = ""

    def __post_init__(self):
        self.roll_no = self.roll_no.strip().upper()
        self.name = " ".join(self.name.split())
        self.course = " ".join(self.course.split())
        self.email = self.email.strip()

        if not self.roll_no:
            raise ValueError("Roll number is required.")
        if not self.name:
            raise ValueError("Name is required.")
        if not isinstance(self.age, int) or self.age < 5 or self.age > 100:
            raise ValueError("Age must be between 5 and 100.")
        if not self.course:
            raise ValueError("Course is required.")
        if self.marks < 0 or self.marks > 100:
            raise ValueError("Marks must be between 0 and 100.")
        if self.email and ("@" not in self.email or "." not in self.email.split("@")[-1]):
            raise ValueError("Please enter a valid email address.")

        self.marks = round(float(self.marks), 2)

    @property
    def grade(self) -> str:
        return get_grade(self.marks)
