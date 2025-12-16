# NDU Facial Recognition Attendance System

A web-based facial recognition attendance system for **Niger Delta University** built with Flask and DeepFace.

## Overview

This system allows students to mark their attendance using facial recognition technology. Lecturers (admins) can create attendance sessions, view records, and export data to CSV.

## Features

### Students
- Register with matric number, name, department, and facial image
- Mark attendance using face verification
- View personal attendance history

### Admins (Lecturers)
- Create and manage courses
- Create attendance sessions
- View attendance records
- Export attendance to CSV

## Technology Stack

- **Backend**: Python 3.10, Flask
- **Database**: SQLite with SQLAlchemy
- **Face Recognition**: DeepFace (CPU-only, using Facenet model)
- **Frontend**: HTML, Bootstrap 5, JavaScript
- **Deployment**: Gunicorn

## Project Structure

```
├── app/
│   ├── __init__.py      # Flask app factory
│   ├── models.py        # Database models
│   ├── routes.py        # Main routes
│   ├── auth.py          # Authentication routes
│   └── face_utils.py    # Face recognition utilities
├── templates/           # Jinja2 HTML templates
├── static/              # CSS and JavaScript files
├── instance/            # SQLite database (auto-created)
├── run.py               # Application entry point
├── requirements.txt     # Python dependencies
├── render.yaml          # Render deployment config
└── README.md
```

## How Facial Recognition Works

1. **Registration**: When a student registers, they capture their face via webcam. The system uses DeepFace with the Facenet model to extract a 128-dimensional face embedding (numerical representation of facial features).

2. **Storage**: The face embedding is stored in the database as JSON. No raw images are stored, improving privacy and storage efficiency.

3. **Verification**: When marking attendance, the student captures their face again. The system extracts a new embedding and compares it with the stored embedding using Euclidean distance. If the distance is below the threshold (0.4), the face is verified.

4. **Duplicate Prevention**: The system prevents marking attendance twice for the same session.

## Local Development Setup

### Prerequisites
- Python 3.10
- Webcam (for face capture)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ndu-attendance-system
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set environment variables:
```bash
export SESSION_SECRET="your-secret-key-here"
```

5. Run the application:
```bash
python run.py
```

6. Open http://localhost:5000 in your browser.

### Default Admin Account
- **ID**: ADMIN001
- **Password**: admin123

## Deploy to Render

### Step 1: Prepare Repository
Push your code to a Git repository (GitHub, GitLab, etc.).

### Step 2: Create Render Account
Sign up at [render.com](https://render.com) if you haven't already.

### Step 3: Create New Web Service
1. Click "New" → "Web Service"
2. Connect your repository
3. Configure the service:
   - **Name**: ndu-attendance-system
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn run:app`

### Step 4: Set Environment Variables
Add these environment variables in Render dashboard:
- `SESSION_SECRET`: Click "Generate" for a secure random value

### Step 5: Deploy
Click "Create Web Service" and wait for deployment to complete.

### Using render.yaml (Alternative)
If you prefer, the included `render.yaml` file will auto-configure everything. Just connect your repo and Render will use this configuration.

## Database Models

- **User**: Student/admin accounts with credentials
- **Course**: Course information (code, name, department)
- **AttendanceSession**: Class sessions created by admins
- **AttendanceRecord**: Individual attendance marks
- **FaceEmbedding**: Facial recognition data for each student

## Security Considerations

- Passwords are hashed using Werkzeug's secure hashing
- Face embeddings are stored instead of raw images
- Session-based authentication with Flask-Login
- CSRF protection via Flask's built-in security

## Limitations

- CPU-only face recognition (no GPU required)
- Single-face detection per image
- Requires good lighting for accurate recognition
- SQLite database (suitable for small-medium scale)

## License

This project is for academic use at Niger Delta University.

## Support

For issues or questions, please contact the Computer Science Department.
"# Facial-recognition" 
