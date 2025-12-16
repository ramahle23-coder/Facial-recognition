"""
Flask Application Factory
Niger Delta University - Facial Recognition Attendance System
"""

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    
    app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///../instance/database.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'main.login'
    login_manager.login_message = 'Please log in to access this page.'
    
    from app.models import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    from app.routes import main_bp
    from app.auth import auth_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    
    with app.app_context():
        db.create_all()
        _seed_default_data()
    
    return app


def _seed_default_data():
    """Create default admin and sample courses if they don't exist."""
    from app.models import User, Course
    from werkzeug.security import generate_password_hash
    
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
    
    if Course.query.count() == 0:
        courses = [
            Course(course_code='CSC301', course_name='Database Management', department='Computer Science'),
            Course(course_code='CSC302', course_name='Software Engineering', department='Computer Science'),
            Course(course_code='CSC303', course_name='Artificial Intelligence', department='Computer Science'),
        ]
        db.session.add_all(courses)
        db.session.commit()
        print('Sample courses created')
