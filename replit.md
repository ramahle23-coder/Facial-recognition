# NDU Facial Recognition Attendance System

## Project Overview
A web-based facial recognition attendance system for Niger Delta University built with Flask and DeepFace.

## Technology Stack
- **Backend**: Python 3.10, Flask, Flask-Login, Flask-SQLAlchemy
- **Database**: SQLite
- **Face Recognition**: DeepFace with Facenet model (CPU-only)
- **Frontend**: HTML, Bootstrap 5, Jinja2 templates, vanilla JavaScript
- **Deployment**: Gunicorn, Render-compatible

## Project Structure
```
├── app/
│   ├── __init__.py      # Flask app factory
│   ├── models.py        # SQLAlchemy database models
│   ├── routes.py        # Main application routes
│   ├── auth.py          # Authentication routes
│   └── face_utils.py    # DeepFace utilities
├── templates/           # Jinja2 HTML templates
│   ├── admin/           # Admin-specific templates
│   └── *.html           # Student/public templates
├── static/
│   ├── css/style.css    # Custom styles
│   └── js/camera.js     # Webcam handling
├── instance/            # SQLite database location
├── run.py               # Application entry point
├── requirements.txt     # Python dependencies
├── render.yaml          # Render deployment config
└── README.md            # Documentation
```

## Key Features
1. Student registration with face capture via webcam
2. Face verification for attendance marking using DeepFace
3. Admin dashboard for course and session management
4. CSV export of attendance records
5. Duplicate attendance prevention per session

## Running the Application
```bash
python run.py
```
The app runs on port 5000.

## Default Credentials
- **Admin**: ADMIN001 / admin123

## Recent Changes
- Initial project setup (December 2025)
- Implemented full facial recognition attendance system
- Added student and admin features
- Created deployment configuration for Render

## User Preferences
- Keep code simple and readable (academic project)
- Use Bootstrap for styling
- Minimal JavaScript (vanilla JS only)
- CPU-only face recognition (no GPU)
