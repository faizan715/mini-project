# Student Attendance Management System

A web application to manage students, mark daily attendance and view attendance percentages. Built with Python, Flask, SQLite and Docker, and deployed on AWS EC2.

**MCA Semester III Mini Project (SIP 321)** by Mohd Faizan, Nawab Shah Alam Khan College of Engineering & Technology, Hyderabad.

## Features

- Admin login with hashed password
- Add, list and delete students (unique roll numbers)
- Mark or update attendance for any date
- Dashboard with today's present and absent counts
- Student-wise attendance percentage report

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, Flask 3.1.0 |
| Security | Werkzeug 3.1.3 |
| Database | SQLite |
| Frontend | HTML, Jinja, CSS |
| Deployment | Docker, AWS EC2 (Ubuntu) |

## Architecture

![Architecture](Mohd_Faizan_MCA_Project_Source_Code/Student_Attendance_Management_System/architecture.png)

## Getting Started

```bash
git clone https://github.com/faizan715/mini-project.git
cd mini-project/Mohd_Faizan_MCA_Project_Source_Code/Student_Attendance_Management_System
```

### Run locally

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Run with Docker

```bash
docker build -t faizan-attendance .
docker run -d --name attendance-app -p 5000:5000 \
  -v attendance-data:/app faizan-attendance
```

Open http://localhost:5000 and sign in with `admin` / `admin123` (demo account only).

## Screenshots

### Login
![Login](Mohd_Faizan_MCA_Project_Source_Code/screenshorts/Screenshot%202026-12-11%20221817.png)

### Dashboard
![Dashboard](Mohd_Faizan_MCA_Project_Source_Code/screenshorts/Screenshot%202026-12-11%20230800.png)

### Student Management
![Students](Mohd_Faizan_MCA_Project_Source_Code/screenshorts/Screenshot%202026-12-11%20230656.png)

### Mark Attendance
![Attendance](Mohd_Faizan_MCA_Project_Source_Code/screenshorts/Screenshot%202026-12-11%20230715.png)

### Reports
![Reports](Mohd_Faizan_MCA_Project_Source_Code/screenshorts/Screenshot%202026-12-11%20230730.png)

## Project Structure

```
.
├── Mohd_Faizan_MCA_Project_Source_Code/Student_Attendance_Management_System/
│   ├── app.py
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── static/
│   └── templates/
├── Mohd_Faizan_MCA_Project_Source_Code/screenshorts/
├── Mohd_Faizan_Mini_Project_Report.docx
└── Mohd_Faizan_Mini_Project_Presentation.pptx
```

## Limitations

This is an academic prototype, not ready for production.

- Single admin account with a demo password
- Plain HTTP and no CSRF protection
- Attendance date is not validated on the server
- Uses the Flask built-in server

## Future Scope

- Faculty and student roles
- CSV / PDF export and monthly reports
- HTTPS, Gunicorn and PostgreSQL
- CI/CD pipeline
