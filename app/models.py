"""
Database Models
Niger Delta University - Facial Recognition Attendance System
"""

from datetime import datetime
from flask_login import UserMixin
from app import db


class User(UserMixin, db.Model):
    """User model for students and admins."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    matric_number = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    face_embedding = db.relationship('FaceEmbedding', backref='user', uselist=False, cascade='all, delete-orphan')
    attendance_records = db.relationship('AttendanceRecord', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.matric_number}>'


class Course(db.Model):
    """Course model."""
    __tablename__ = 'courses'
    
    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    course_name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    sessions = db.relationship('AttendanceSession', backref='course', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Course {self.course_code}>'


class AttendanceSession(db.Model):
    """Attendance session model - represents a class session."""
    __tablename__ = 'attendance_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    session_name = db.Column(db.String(100), nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    start_time = db.Column(db.Time, nullable=True)
    end_time = db.Column(db.Time, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    records = db.relationship('AttendanceRecord', backref='session', lazy='dynamic', cascade='all, delete-orphan')
    admin = db.relationship('User', foreign_keys=[created_by])
    
    def __repr__(self):
        return f'<AttendanceSession {self.session_name}>'


class AttendanceRecord(db.Model):
    """Attendance record - marks student attendance for a session."""
    __tablename__ = 'attendance_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    session_id = db.Column(db.Integer, db.ForeignKey('attendance_sessions.id'), nullable=False)
    marked_at = db.Column(db.DateTime, default=datetime.utcnow)
    verification_score = db.Column(db.Float, nullable=True)
    
    __table_args__ = (
        db.UniqueConstraint('user_id', 'session_id', name='unique_attendance'),
    )
    
    def __repr__(self):
        return f'<AttendanceRecord User:{self.user_id} Session:{self.session_id}>'


class FaceEmbedding(db.Model):
    """Face embedding storage for facial recognition."""
    __tablename__ = 'face_embeddings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    embedding_data = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<FaceEmbedding User:{self.user_id}>'
