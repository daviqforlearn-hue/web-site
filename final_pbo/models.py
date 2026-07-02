from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """
    Model User untuk Authentication dan Otorisasi
    Menyimpan informasi pengguna dan password terenkripsi
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship dengan Task
    tasks = db.relationship('Task', backref='owner', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def set_password(self, password):
        """Hash dan simpan password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verifikasi password dengan hash"""
        return check_password_hash(self.password_hash, password)
    
    def get_id(self):
        """Return user id untuk Flask-Login"""
        return str(self.id)


class Task(db.Model):
    """
    Model Task untuk Manajemen Deadline & Prioritas Tugas
    Menyimpan informasi task dengan deadline dan status
    """
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    # Status: 'pending', 'in_progress', 'completed'
    status = db.Column(db.String(20), nullable=False, default='pending', index=True)
    
    # Prioritas: 1=Low, 2=Medium, 3=High, 4=Urgent
    priority = db.Column(db.Integer, nullable=False, default=2)
    
    # Deadline management
    deadline = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<Task {self.title} (Priority: {self.priority})>'
    
    @property
    def is_overdue(self):
        """Check apakah task sudah melewati deadline"""
        if self.status == 'completed':
            return False
        return datetime.utcnow() > self.deadline
    
    @property
    def days_until_deadline(self):
        """Hitung hari tersisa sampai deadline"""
        if self.status == 'completed':
            return 0
        delta = self.deadline - datetime.utcnow()
        return delta.days if delta.days >= 0 else -delta.days
    
    @property
    def priority_label(self):
        """Convert priority number ke label"""
        priority_map = {
            1: 'Low',
            2: 'Medium',
            3: 'High',
            4: 'Urgent'
        }
        return priority_map.get(self.priority, 'Unknown')
    
    @property
    def status_label(self):
        """Convert status ke readable label"""
        status_map = {
            'pending': 'Pending',
            'in_progress': 'In Progress',
            'completed': 'Completed'
        }
        return status_map.get(self.status, self.status)
    
    @staticmethod
    def calculate_task_order(tasks):
        """
        Sort tasks berdasarkan:
        1. Status (Completed last)
        2. Priority (High first)
        3. Days until deadline (Overdue first)
        """
        def sort_key(task):
            status_order = {'pending': 0, 'in_progress': 1, 'completed': 2}
            return (
                status_order.get(task.status, 3),
                -task.priority,  # Higher priority first (negative for descending)
                task.days_until_deadline  # Overdue first
            )
        
        return sorted(tasks, key=sort_key)