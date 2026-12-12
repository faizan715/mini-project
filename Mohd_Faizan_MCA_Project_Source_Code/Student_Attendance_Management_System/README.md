# Student Attendance Management System

MCA Semester III mini project built with Python, Flask, SQLite and Docker.

## Features
- Admin login
- Add/list/delete students
- Mark or update daily attendance
- Attendance percentage report
- SQLite persistence

## Run locally
1. Install Python 3.10+.
2. Create and activate a virtual environment.
3. Run `pip install -r requirements.txt`.
4. Run `python app.py`.
5. Open http://127.0.0.1:5000.

Demo login: `admin` / `admin123` (change this before any real deployment).

## Run with Docker
```bash
docker build -t faizan-attendance .
docker run -d --name attendance-app -p 5000:5000 \
  -v attendance-data:/app attendance-app
```
Open http://localhost:5000.

For production, set a strong `SECRET_KEY`, change the demo password, use HTTPS,
and store the SQLite database on a dedicated persistent volume. This is an
academic prototype, not a production-ready institutional system.
