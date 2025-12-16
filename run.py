"""
Application Entry Point
Niger Delta University - Facial Recognition Attendance System
"""

from app import create_app, db
from app.models import User, Course
from werkzeug.security import generate_password_hash

app = create_app()


def create_default_admin():
    """Create a default admin user if none exists."""
    with app.app_context():
        admin = User.query.filter_by(is_admin=True).first()
        if not admin:
            admin = User(
                matric_number='ADMIN001',
                full_name='System Administrator',
                department='Administration',
                password_hash=generate_password_hash('admin123'),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print('Default admin created: ADMIN001 / admin123')


def create_sample_courses():
    """Create sample courses if none exist."""
    with app.app_context():
        if Course.query.count() == 0:
            courses = [
                Course(course_code='CSC301', course_name='Database Management', department='Computer Science'),
                Course(course_code='CSC302', course_name='Software Engineering', department='Computer Science'),
                Course(course_code='CSC303', course_name='Artificial Intelligence', department='Computer Science'),
            ]
            db.session.add_all(courses)
            db.session.commit()
            print('Sample courses created')


if __name__ == '__main__':
    create_default_admin()
    create_sample_courses()
    app.run(host='0.0.0.0', port=5000, debug=True)
