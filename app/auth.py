"""
Authentication Routes
Niger Delta University - Facial Recognition Attendance System
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models import User, Course
from app.face_utils import extract_face_embedding, embedding_to_json

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Student registration route."""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    courses = Course.query.all()
    
    if request.method == 'POST':
        matric_number = request.form.get('matric_number', '').strip().upper()
        full_name = request.form.get('full_name', '').strip()
        department = request.form.get('department', '').strip()
        course_code = request.form.get('course_code', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        face_image = request.form.get('face_image', '')
        
        if not all([matric_number, full_name, department, password, face_image]):
            flash('Please fill in all required fields and capture your face.', 'error')
            return render_template('register.html', courses=courses)
        
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('register.html', courses=courses)
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('register.html', courses=courses)
        
        existing_user = User.query.filter_by(matric_number=matric_number).first()
        if existing_user:
            flash('A user with this matric number already exists.', 'error')
            return render_template('register.html', courses=courses)
        
        face_result = extract_face_embedding(face_image)
        if not face_result['success']:
            flash(face_result['message'], 'error')
            return render_template('register.html', courses=courses)
        
        try:
            new_user = User(
                matric_number=matric_number,
                full_name=full_name,
                department=department,
                password_hash=generate_password_hash(password),
                is_admin=False
            )
            db.session.add(new_user)
            db.session.flush()
            
            from app.models import FaceEmbedding
            face_embedding = FaceEmbedding(
                user_id=new_user.id,
                embedding_data=embedding_to_json(face_result['embedding'])
            )
            db.session.add(face_embedding)
            db.session.commit()
            
            flash('Registration successful! You can now log in.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Registration failed: {str(e)}', 'error')
            return render_template('register.html', courses=courses)
    
    return render_template('register.html', courses=courses)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login route."""
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for('main.admin_dashboard'))
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        matric_number = request.form.get('matric_number', '').strip().upper()
        password = request.form.get('password', '')
        
        if not matric_number or not password:
            flash('Please enter your matric number and password.', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(matric_number=matric_number).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash(f'Welcome back, {user.full_name}!', 'success')
            
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            
            if user.is_admin:
                return redirect(url_for('main.admin_dashboard'))
            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid matric number or password.', 'error')
    
    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """User logout route."""
    logout_user()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('main.index'))
