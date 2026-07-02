-- ============================================================================
-- Sistem Informasi Manajemen Deadline & Prioritas Tugas
-- Database Schema untuk PostgreSQL atau SQLite
-- ============================================================================

-- Tabel Users (untuk Authentication)
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabel Tasks (untuk Task Management)
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'pending' NOT NULL,
    priority INTEGER DEFAULT 2 NOT NULL,
    deadline TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Index untuk query optimization
CREATE INDEX IF NOT EXISTS idx_tasks_user_id ON tasks(user_id);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_deadline ON tasks(deadline);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- ============================================================================
-- KETERANGAN FIELD
-- ============================================================================

-- USERS TABLE
-- id: Primary key
-- username: Unique username untuk login (3-80 karakter)
-- email: Email unik (format valid dengan @)
-- password_hash: Password terenkripsi dengan Werkzeug
-- full_name: Nama lengkap user
-- created_at: Timestamp pembuatan user
-- updated_at: Timestamp update terakhir

-- TASKS TABLE
-- id: Primary key
-- user_id: Foreign key ke users table (one-to-many relationship)
-- title: Judul task (max 255 karakter)
-- description: Deskripsi detail task (optional)
-- status: Status task (pending, in_progress, completed)
-- priority: Level prioritas:
--   1 = Low (Rendah)
--   2 = Medium (Sedang) - default
--   3 = High (Tinggi)
--   4 = Urgent (Sangat Penting)
-- deadline: Tanggal dan waktu deadline task
-- created_at: Timestamp pembuatan task
-- updated_at: Timestamp update terakhir
-- completed_at: Timestamp penyelesaian task (NULL jika belum selesai)

-- ============================================================================
-- SAMPLE DATA (Opsional - untuk testing)
-- ============================================================================

-- Uncomment bawah ini untuk membuat sample data

-- INSERT INTO users (username, email, password_hash, full_name) VALUES
-- ('admin', 'admin@example.com', 'pbkdf2:sha256:600000$...(hashed password)', 'Administrator');

-- INSERT INTO tasks (user_id, title, description, status, priority, deadline) VALUES
-- (1, 'Buat Dashboard', 'Membuat dashboard dengan statistik task', 'in_progress', 3, datetime('now', '+3 days')),
-- (1, 'Testing Fitur', 'Testing semua fitur aplikasi', 'pending', 4, datetime('now', '+1 days')),
-- (1, 'Dokumentasi', 'Menulis dokumentasi proyek', 'pending', 2, datetime('now', '+7 days'));