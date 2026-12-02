# Student Record Manager

A Student Record Management mini-project in Python with both an animated Flask web interface and a terminal CLI, backed by SQLite.

## Features
- Add, view, search, update, and delete student records
- Automatic grade calculation (`A+` to `F`) from marks
- Sort by roll number, name, marks, or course, plus grade filter pills in the web UI
- Live class statistics (total students, average, highest/lowest score, toppers)
- Export records to CSV
- Load sample records with one click (or option `8` in CLI)

## Files
- `app.py` - Flask web server and JSON API
- `templates/index.html` - Web UI layout
- `static/style.css` - Styling and animations
- `static/app.js` - Client-side interactions, animated counters, and modals
- `main.py` - Terminal CLI version
- `student.py` - `Student` dataclass, validation, and grade logic
- `db.py` - SQLite database functions and CSV export
- `test_app.py` - Unit and web API tests

## Run the Web App
Requires Python 3.10+ and Flask (`pip install -r requirements.txt`):

```powershell
python app.py
```

Then open http://127.0.0.1:5000 in your browser.

## Run the Terminal CLI

```powershell
python main.py
```

## Run Tests

```powershell
python -m unittest -v
```
