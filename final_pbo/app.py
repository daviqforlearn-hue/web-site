"""
Sistem Informasi Manajemen Deadline & Prioritas Tugas
Main Flask Application dengan Authentication, CRUD, dan Task Management
"""

import os
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

from models import db, User, Task

# Load environment variables
load_dotenv()

# ============================================================================
# FLASK APP CONFIGURATION
# ============================================================================

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL',
    'sqlite:///task_management.db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SESSION_PERMANENT'] = False

# Initialize extensions
db.init_app(app)

# Setup Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Silakan login terlebih dahulu'
login_manager.login_message_category = 'warning'

@login_manager.user_loader
def load_user(user_id):
    """Load user dari database berdasarkan ID"""
    return User.query.get(int(user_id))

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 Not Found"""
    return render_template('error.html', 
                         error_code=404, 
                         error_message='Halaman tidak ditemukan'), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 Internal Server Error"""
    db.session.rollback()
    return render_template('error.html', 
                         error_code=500, 
                         error_message='Terjadi kesalahan server'), 500

# ============================================================================
# AUTHENTICATION ROUTES
# ============================================================================

@app.route('/register', methods=['GET', 'POST'])
def register():
    """
    Route untuk registrasi user baru
    GET: Tampilkan form registrasi
    POST: Proses pendaftaran user
    """
    if request.method == 'POST':
        # Pengambilan data dari form
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        password_confirm = request.form.get('password_confirm', '')
        full_name = request.form.get('full_name', '').strip()
        
        # Validasi input
        errors = []
        
        # Validasi field wajib diisi
        if not username:
            errors.append('Username tidak boleh kosong')
        if not email:
            errors.append('Email tidak boleh kosong')
        if not password:
            errors.append('Password tidak boleh kosong')
        if not full_name:
            errors.append('Nama lengkap tidak boleh kosong')
        
        # Validasi panjang username
        if len(username) < 3:
            errors.append('Username minimal 3 karakter')
        
        # Validasi format email
        if email and '@' not in email:
            errors.append('Format email tidak valid')
        
        # Validasi panjang password
        if len(password) < 6:
            errors.append('Password minimal 6 karakter')
        
        # Validasi password konfirmasi
        if password != password_confirm:
            errors.append('Password dan konfirmasi password tidak cocok')
        
        # Cek duplikasi username
        if User.query.filter_by(username=username).first():
            errors.append('Username sudah terdaftar')
        
        # Cek duplikasi email
        if User.query.filter_by(email=email).first():
            errors.append('Email sudah terdaftar')
        
        # Jika ada error, tampilkan
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('auth/register.html')
        
        # Buat user baru
        try:
            new_user = User(
                username=username,
                email=email,
                full_name=full_name
            )
            new_user.set_password(password)
            
            db.session.add(new_user)
            db.session.commit()
            
            flash('Registrasi berhasil! Silakan login.', 'success')
            return redirect(url_for('login'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Terjadi kesalahan: {str(e)}', 'danger')
            return render_template('auth/register.html')
    
    return render_template('auth/register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Route untuk login user
    GET: Tampilkan form login
    POST: Proses login
    """
    if request.method == 'POST':
        # Pengambilan data dari form
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember_me') is not None
        
        # Validasi input wajib diisi
        if not username:
            flash('Username tidak boleh kosong', 'warning')
            return render_template('auth/login.html')
        
        if not password:
            flash('Password tidak boleh kosong', 'warning')
            return render_template('auth/login.html')
        
        # Cari user berdasarkan username
        user = User.query.filter_by(username=username).first()
        
        # Verifikasi password
        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash(f'Selamat datang kembali, {user.full_name}!', 'success')
            
            # Redirect ke next page atau dashboard
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('dashboard'))
        else:
            flash('Username atau password salah', 'danger')
            return render_template('auth/login.html')
    
    return render_template('auth/login.html')


@app.route('/logout')
@login_required
def logout():
    """Route untuk logout user"""
    logout_user()
    flash('Anda telah logout', 'info')
    return redirect(url_for('login'))

# ============================================================================
# DASHBOARD ROUTE
# ============================================================================

@app.route('/')
@app.route('/dashboard')
@login_required
def dashboard():
    """
    Dashboard menampilkan:
    1. Informasi user yang sedang login
    2. Menu navigasi aplikasi
    3. Statistik task
    """
    # Ambil semua task user
    all_tasks = Task.query.filter_by(user_id=current_user.id).all()
    
    # Hitung statistik
    total_tasks = len(all_tasks)
    completed_tasks = len([t for t in all_tasks if t.status == 'completed'])
    pending_tasks = len([t for t in all_tasks if t.status == 'pending'])
    in_progress_tasks = len([t for t in all_tasks if t.status == 'in_progress'])
    overdue_tasks = len([t for t in all_tasks if t.is_overdue])
    
    # Ambil 5 task dengan prioritas tertinggi yang belum selesai
    upcoming_tasks = Task.query.filter_by(
        user_id=current_user.id,
        status='pending'
    ).order_by(
        Task.priority.desc(),
        Task.deadline
    ).limit(5).all()
    
    stats = {
        'total': total_tasks,
        'completed': completed_tasks,
        'pending': pending_tasks,
        'in_progress': in_progress_tasks,
        'overdue': overdue_tasks
    }
    
    return render_template('dashboard.html',
                         user=current_user,
                         stats=stats,
                         upcoming_tasks=upcoming_tasks)

# ============================================================================
# TASK CRUD ROUTES
# ============================================================================

@app.route('/tasks')
@login_required
def list_tasks():
    """
    GET: Tampilkan daftar semua task user
    Diurutkan berdasarkan:
    1. Status (pending -> in_progress -> completed)
    2. Priority (Urgent -> High -> Medium -> Low)
    3. Days until deadline (overdue first)
    """
    # Ambil semua task user dari database
    all_tasks = Task.query.filter_by(user_id=current_user.id).all()
    
    # Urutkan task berdasarkan priority, deadline, dan status
    sorted_tasks = Task.calculate_task_order(all_tasks)
    
    # Filter berdasarkan status jika ada parameter
    filter_status = request.args.get('status', 'all')
    if filter_status != 'all':
        sorted_tasks = [t for t in sorted_tasks if t.status == filter_status]
    
    # Filter berdasarkan priority jika ada parameter
    filter_priority = request.args.get('priority', 'all')
    if filter_priority != 'all':
        try:
            priority_int = int(filter_priority)
            sorted_tasks = [t for t in sorted_tasks if t.priority == priority_int]
        except ValueError:
            pass
    
    return render_template('task/list.html',
                         tasks=sorted_tasks,
                         filter_status=filter_status,
                         filter_priority=filter_priority)


@app.route('/tasks/create', methods=['GET', 'POST'])
@login_required
def create_task():
    """
    GET: Tampilkan form membuat task baru
    POST: Simpan task baru ke database
    """
    if request.method == 'POST':
        # Pengambilan data dari form
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        priority = request.form.get('priority', '2')
        deadline_str = request.form.get('deadline', '')
        
        # Validasi input
        errors = []
        
        if not title:
            errors.append('Judul task tidak boleh kosong')
        
        if not deadline_str:
            errors.append('Deadline tidak boleh kosong')
        
        if len(title) > 255:
            errors.append('Judul task maksimal 255 karakter')
        
        # Validasi priority
        try:
            priority = int(priority)
            if priority not in [1, 2, 3, 4]:
                errors.append('Priority tidak valid')
        except ValueError:
            errors.append('Priority harus berupa angka')
        
        # Validasi deadline
        try:
            deadline = datetime.strptime(deadline_str, '%Y-%m-%dT%H:%M')
            if deadline <= datetime.utcnow():
                errors.append('Deadline tidak boleh di masa lalu')
        except ValueError:
            errors.append('Format deadline tidak valid')
        
        if errors:
            for error in errors:
                flash(error, 'warning')
            return render_template('task/create.html')
        
        # Buat task baru
        try:
            new_task = Task(
                user_id=current_user.id,
                title=title,
                description=description,
                priority=priority,
                deadline=deadline,
                status='pending'
            )
            
            db.session.add(new_task)
            db.session.commit()
            
            flash(f'Task "{title}" berhasil dibuat!', 'success')
            return redirect(url_for('list_tasks'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Terjadi kesalahan: {str(e)}', 'danger')
            return render_template('task/create.html')
    
    return render_template('task/create.html')


@app.route('/tasks/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    """
    GET: Tampilkan form edit task
    POST: Update task ke database
    """
    # Ambil task dari database
    task = Task.query.get_or_404(task_id)
    
    # Cek apakah task milik user yang sedang login
    if task.user_id != current_user.id:
        flash('Anda tidak memiliki akses ke task ini', 'danger')
        return redirect(url_for('list_tasks'))
    
    if request.method == 'POST':
        # Pengambilan data dari form
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        status = request.form.get('status', 'pending')
        priority = request.form.get('priority', '2')
        deadline_str = request.form.get('deadline', '')
        
        # Validasi input
        errors = []
        
        if not title:
            errors.append('Judul task tidak boleh kosong')
        
        if not deadline_str:
            errors.append('Deadline tidak boleh kosong')
        
        if len(title) > 255:
            errors.append('Judul task maksimal 255 karakter')
        
        if status not in ['pending', 'in_progress', 'completed']:
            errors.append('Status tidak valid')
        
        # Validasi priority
        try:
            priority = int(priority)
            if priority not in [1, 2, 3, 4]:
                errors.append('Priority tidak valid')
        except ValueError:
            errors.append('Priority harus berupa angka')
        
        # Validasi deadline
        try:
            deadline = datetime.strptime(deadline_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            errors.append('Format deadline tidak valid')
        
        if errors:
            for error in errors:
                flash(error, 'warning')
            return render_template('task/edit.html', task=task)
        
        # Update task
        try:
            task.title = title
            task.description = description
            task.status = status
            task.priority = priority
            task.deadline = deadline
            task.updated_at = datetime.utcnow()
            
            # Set completed_at jika status menjadi completed
            if status == 'completed' and task.completed_at is None:
                task.completed_at = datetime.utcnow()
            elif status != 'completed':
                task.completed_at = None
            
            db.session.commit()
            
            flash(f'Task "{title}" berhasil diupdate!', 'success')
            return redirect(url_for('list_tasks'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Terjadi kesalahan: {str(e)}', 'danger')
            return render_template('task/edit.html', task=task)
    
    # Format deadline untuk input datetime
    if task.deadline:
        deadline_formatted = task.deadline.strftime('%Y-%m-%dT%H:%M')
    else:
        deadline_formatted = ''
    
    return render_template('task/edit.html',
                         task=task,
                         deadline_formatted=deadline_formatted)


@app.route('/tasks/<int:task_id>/delete', methods=['POST'])
@login_required
def delete_task(task_id):
    """
    DELETE: Hapus task dari database
    """
    # Ambil task dari database
    task = Task.query.get_or_404(task_id)
    
    # Cek apakah task milik user yang sedang login
    if task.user_id != current_user.id:
        flash('Anda tidak memiliki akses ke task ini', 'danger')
        return redirect(url_for('list_tasks'))
    
    try:
        task_title = task.title
        db.session.delete(task)
        db.session.commit()
        
        flash(f'Task "{task_title}" berhasil dihapus!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Terjadi kesalahan: {str(e)}', 'danger')
    
    return redirect(url_for('list_tasks'))


@app.route('/tasks/<int:task_id>/toggle-status', methods=['POST'])
@login_required
def toggle_task_status(task_id):
    """
    Toggle status task antara pending, in_progress, dan completed
    """
    task = Task.query.get_or_404(task_id)
    
    if task.user_id != current_user.id:
        flash('Anda tidak memiliki akses ke task ini', 'danger')
        return redirect(url_for('list_tasks'))
    
    try:
        # Status transitions: pending -> in_progress -> completed -> pending
        status_cycle = {
            'pending': 'in_progress',
            'in_progress': 'completed',
            'completed': 'pending'
        }
        
        task.status = status_cycle.get(task.status, 'pending')
        task.updated_at = datetime.utcnow()
        
        if task.status == 'completed' and task.completed_at is None:
            task.completed_at = datetime.utcnow()
        elif task.status != 'completed':
            task.completed_at = None
        
        db.session.commit()
        flash(f'Status task diubah menjadi {task.status_label}', 'info')
    
    except Exception as e:
        db.session.rollback()
        flash(f'Terjadi kesalahan: {str(e)}', 'danger')
    
    return redirect(request.referrer or url_for('list_tasks'))

# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

@app.before_request
def create_tables():
    """Buat tabel database jika belum ada"""
    db.create_all()


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    # Get port dari environment variable, default ke 5000
    port = int(os.getenv('PORT', 5000))
    
    # Untuk production (Render), gunakan gunicorn
    # Untuk development, gunakan Flask development server
    app.run(
        host='0.0.0.0',
        port=port,
        debug=os.getenv('FLASK_ENV') == 'development'
    )