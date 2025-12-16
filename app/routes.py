"""
Main Routes
Niger Delta University - Facial Recognition Attendance System
"""

import io
import csv
from datetime import datetime, date
from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_required, current_user
from app import db
from app.models import User, Course, AttendanceSession, AttendanceRecord, FaceEmbedding
from app.face_utils import verify_face
from functools import wraps

main_bp = Blueprint('main', __name__)


def admin_required(f):
    """Decorator to require admin access."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('You need admin privileges to access this page.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function


@main_bp.route('/')
def index():
    """Home page."""
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for('main.admin_dashboard'))
        return redirect(url_for('main.dashboard'))
    return render_template('index.html')


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Student dashboard."""
    if current_user.is_admin:
        return redirect(url_for('main.admin_dashboard'))
    
    active_sessions = AttendanceSession.query.filter_by(is_active=True).all()
    
    recent_attendance = AttendanceRecord.query.filter_by(user_id=current_user.id)\
        .order_by(AttendanceRecord.marked_at.desc()).limit(5).all()
    
    total_attendance = AttendanceRecord.query.filter_by(user_id=current_user.id).count()
    
    has_face = current_user.face_embedding is not None
    
    return render_template('dashboard.html', 
                         active_sessions=active_sessions,
                         recent_attendance=recent_attendance,
                         total_attendance=total_attendance,
                         has_face=has_face)


@main_bp.route('/capture-face', methods=['GET', 'POST'])
@login_required
def capture_face():
    """Update face embedding."""
    if current_user.is_admin:
        flash('Admins do not need to register faces.', 'info')
        return redirect(url_for('main.admin_dashboard'))
    
    if request.method == 'POST':
        face_image = request.form.get('face_image', '')
        
        if not face_image:
            flash('Please capture your face image.', 'error')
            return render_template('capture_face.html')
        
        from app.face_utils import extract_face_embedding, embedding_to_json
        
        result = extract_face_embedding(face_image)
        
        if not result['success']:
            flash(result['message'], 'error')
            return render_template('capture_face.html')
        
        try:
            if current_user.face_embedding:
                current_user.face_embedding.embedding_data = embedding_to_json(result['embedding'])
                current_user.face_embedding.updated_at = datetime.utcnow()
            else:
                new_embedding = FaceEmbedding(
                    user_id=current_user.id,
                    embedding_data=embedding_to_json(result['embedding'])
                )
                db.session.add(new_embedding)
            
            db.session.commit()
            flash('Face registered successfully!', 'success')
            return redirect(url_for('main.dashboard'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error saving face data: {str(e)}', 'error')
    
    return render_template('capture_face.html')


@main_bp.route('/mark-attendance', methods=['GET', 'POST'])
@login_required
def mark_attendance():
    """Mark attendance using facial recognition."""
    if current_user.is_admin:
        flash('Admins cannot mark attendance.', 'info')
        return redirect(url_for('main.admin_dashboard'))
    
    if not current_user.face_embedding:
        flash('Please register your face first.', 'warning')
        return redirect(url_for('main.capture_face'))
    
    active_sessions = AttendanceSession.query.filter_by(is_active=True).all()
    
    if request.method == 'POST':
        session_id = request.form.get('session_id')
        face_image = request.form.get('face_image', '')
        
        if not session_id:
            flash('Please select a session.', 'error')
            return render_template('mark_attendance.html', sessions=active_sessions)
        
        if not face_image:
            flash('Please capture your face.', 'error')
            return render_template('mark_attendance.html', sessions=active_sessions)
        
        session = AttendanceSession.query.get(session_id)
        if not session or not session.is_active:
            flash('Invalid or inactive session.', 'error')
            return render_template('mark_attendance.html', sessions=active_sessions)
        
        existing_record = AttendanceRecord.query.filter_by(
            user_id=current_user.id,
            session_id=session_id
        ).first()
        
        if existing_record:
            flash('You have already marked attendance for this session.', 'warning')
            return render_template('mark_attendance.html', sessions=active_sessions)
        
        verification = verify_face(face_image, current_user.face_embedding.embedding_data)
        
        if not verification['verified']:
            flash(verification['message'], 'error')
            return render_template('mark_attendance.html', sessions=active_sessions)
        
        try:
            record = AttendanceRecord(
                user_id=current_user.id,
                session_id=session_id,
                verification_score=verification.get('confidence', 0)
            )
            db.session.add(record)
            db.session.commit()
            
            flash(f'Attendance marked successfully for {session.session_name}!', 'success')
            return redirect(url_for('main.dashboard'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error marking attendance: {str(e)}', 'error')
    
    return render_template('mark_attendance.html', sessions=active_sessions)


@main_bp.route('/attendance-history')
@login_required
def attendance_history():
    """View attendance history."""
    if current_user.is_admin:
        return redirect(url_for('main.admin_dashboard'))
    
    records = AttendanceRecord.query.filter_by(user_id=current_user.id)\
        .order_by(AttendanceRecord.marked_at.desc()).all()
    
    return render_template('attendance_history.html', records=records)


@main_bp.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    """Admin dashboard."""
    total_students = User.query.filter_by(is_admin=False).count()
    total_courses = Course.query.count()
    total_sessions = AttendanceSession.query.count()
    active_sessions = AttendanceSession.query.filter_by(is_active=True).count()
    
    recent_sessions = AttendanceSession.query.order_by(
        AttendanceSession.created_at.desc()
    ).limit(5).all()
    
    return render_template('admin/dashboard.html',
                         total_students=total_students,
                         total_courses=total_courses,
                         total_sessions=total_sessions,
                         active_sessions=active_sessions,
                         recent_sessions=recent_sessions)


@main_bp.route('/admin/courses', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_courses():
    """Manage courses."""
    if request.method == 'POST':
        course_code = request.form.get('course_code', '').strip().upper()
        course_name = request.form.get('course_name', '').strip()
        department = request.form.get('department', '').strip()
        
        if not all([course_code, course_name, department]):
            flash('Please fill in all fields.', 'error')
        else:
            existing = Course.query.filter_by(course_code=course_code).first()
            if existing:
                flash('A course with this code already exists.', 'error')
            else:
                try:
                    course = Course(
                        course_code=course_code,
                        course_name=course_name,
                        department=department
                    )
                    db.session.add(course)
                    db.session.commit()
                    flash(f'Course {course_code} created successfully!', 'success')
                except Exception as e:
                    db.session.rollback()
                    flash(f'Error creating course: {str(e)}', 'error')
    
    courses = Course.query.order_by(Course.course_code).all()
    return render_template('admin/courses.html', courses=courses)


@main_bp.route('/admin/sessions', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_sessions():
    """Manage attendance sessions."""
    courses = Course.query.order_by(Course.course_code).all()
    
    if request.method == 'POST':
        course_id = request.form.get('course_id')
        session_name = request.form.get('session_name', '').strip()
        session_date = request.form.get('session_date')
        
        if not all([course_id, session_name, session_date]):
            flash('Please fill in all required fields.', 'error')
        else:
            try:
                session = AttendanceSession(
                    course_id=course_id,
                    session_name=session_name,
                    date=datetime.strptime(session_date, '%Y-%m-%d').date(),
                    is_active=True,
                    created_by=current_user.id
                )
                db.session.add(session)
                db.session.commit()
                flash(f'Session "{session_name}" created successfully!', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error creating session: {str(e)}', 'error')
    
    sessions = AttendanceSession.query.order_by(
        AttendanceSession.date.desc()
    ).all()
    
    return render_template('admin/sessions.html', sessions=sessions, courses=courses)


@main_bp.route('/admin/session/<int:session_id>/toggle')
@login_required
@admin_required
def toggle_session(session_id):
    """Toggle session active status."""
    session = AttendanceSession.query.get_or_404(session_id)
    session.is_active = not session.is_active
    db.session.commit()
    
    status = 'activated' if session.is_active else 'deactivated'
    flash(f'Session {status} successfully.', 'success')
    return redirect(url_for('main.manage_sessions'))


@main_bp.route('/admin/records')
@login_required
@admin_required
def view_records():
    """View all attendance records."""
    session_id = request.args.get('session_id', type=int)
    
    sessions = AttendanceSession.query.order_by(AttendanceSession.date.desc()).all()
    
    if session_id:
        records = AttendanceRecord.query.filter_by(session_id=session_id)\
            .order_by(AttendanceRecord.marked_at.desc()).all()
        selected_session = AttendanceSession.query.get(session_id)
    else:
        records = AttendanceRecord.query.order_by(
            AttendanceRecord.marked_at.desc()
        ).limit(50).all()
        selected_session = None
    
    return render_template('admin/records.html', 
                         records=records, 
                         sessions=sessions,
                         selected_session=selected_session)


@main_bp.route('/admin/export/<int:session_id>')
@login_required
@admin_required
def export_attendance(session_id):
    """Export attendance to CSV."""
    session = AttendanceSession.query.get_or_404(session_id)
    records = AttendanceRecord.query.filter_by(session_id=session_id).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow(['Matric Number', 'Full Name', 'Department', 'Time Marked', 'Verification Score'])
    
    for record in records:
        writer.writerow([
            record.user.matric_number,
            record.user.full_name,
            record.user.department,
            record.marked_at.strftime('%Y-%m-%d %H:%M:%S'),
            f'{record.verification_score:.1f}%' if record.verification_score else 'N/A'
        ])
    
    output.seek(0)
    
    filename = f"attendance_{session.course.course_code}_{session.date.strftime('%Y%m%d')}.csv"
    
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )
