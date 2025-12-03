"""
Simple authentication module for IFS Configuration Analyzer
Two roles: Admin (full access) and User (read-only)
"""

import sqlite3
import hashlib
import secrets
from datetime import datetime, timedelta
from contextlib import contextmanager

DATABASE_FILE = 'users.db'

@contextmanager
def get_db():
    """Context manager for database connections"""
    conn = sqlite3.connect(DATABASE_FILE)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    """Initialize database with users and sessions tables"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Create default users if none exist
        cursor.execute('SELECT COUNT(*) as count FROM users')
        if cursor.fetchone()['count'] == 0:
            create_default_users()

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_default_users():
    """Create default admin and user accounts"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Admin user
        admin_hash = hash_password('admin123')
        cursor.execute('''
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
        ''', ('admin', admin_hash, 'admin'))
        
        # Regular user
        user_hash = hash_password('user123')
        cursor.execute('''
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
        ''', ('user', user_hash, 'user'))
        
        print("[OK] Default users created:")
        print("   Admin - username: admin, password: admin123")
        print("   User  - username: user,  password: user123")

def authenticate(username, password):
    """Authenticate user and return user data if valid"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        password_hash = hash_password(password)
        
        cursor.execute('''
            SELECT id, username, role
            FROM users
            WHERE username = ? AND password_hash = ?
        ''', (username, password_hash))
        
        user = cursor.fetchone()
        
        if user:
            return {
                'id': user['id'],
                'username': user['username'],
                'role': user['role']
            }
        
        return None

def create_session(user_id):
    """Create a session for user and return session token"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Generate unique token
        token = secrets.token_urlsafe(32)
        
        # Session expires in 24 hours
        expires_at = datetime.now() + timedelta(hours=24)
        
        cursor.execute('''
            INSERT INTO sessions (token, user_id, expires_at)
            VALUES (?, ?, ?)
        ''', (token, user_id, expires_at))
        
        return token

def validate_session(token):
    """Validate session token and return user data if valid"""
    if not token:
        return None
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT u.id, u.username, u.role, s.expires_at
            FROM sessions s
            JOIN users u ON s.user_id = u.id
            WHERE s.token = ?
        ''', (token,))
        
        result = cursor.fetchone()
        
        if result:
            # Check if session expired
            expires_at = datetime.fromisoformat(result['expires_at'])
            if expires_at > datetime.now():
                return {
                    'id': result['id'],
                    'username': result['username'],
                    'role': result['role']
                }
            else:
                # Delete expired session
                cursor.execute('DELETE FROM sessions WHERE token = ?', (token,))
        
        return None

def delete_session(token):
    """Delete session (logout)"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM sessions WHERE token = ?', (token,))

def cleanup_expired_sessions():
    """Remove expired sessions from database"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM sessions WHERE expires_at < ?', (datetime.now(),))

# ============================================================================
# USER MANAGEMENT FUNCTIONS (Admin Operations)
# ============================================================================

def get_all_users():
    """Get all users from database"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, username, role, created_at
            FROM users
            ORDER BY created_at DESC
        ''')
        users = []
        for row in cursor.fetchall():
            users.append({
                'id': row['id'],
                'username': row['username'],
                'role': row['role'],
                'created_at': row['created_at']
            })
        return users

def get_user_by_id(user_id):
    """Get user by ID"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, username, role, created_at
            FROM users
            WHERE id = ?
        ''', (user_id,))
        user = cursor.fetchone()
        if user:
            return {
                'id': user['id'],
                'username': user['username'],
                'role': user['role'],
                'created_at': user['created_at']
            }
        return None

def create_user(username, password, role='user'):
    """Create a new user"""
    if role not in ['admin', 'user']:
        raise ValueError("Role must be 'admin' or 'user'")
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Check if username already exists
        cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
        if cursor.fetchone():
            raise ValueError(f"Username '{username}' already exists")
        
        password_hash = hash_password(password)
        
        cursor.execute('''
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
        ''', (username, password_hash, role))
        
        return cursor.lastrowid

def update_user(user_id, username=None, role=None):
    """Update user information (not password)"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Check if user exists
        cursor.execute('SELECT id FROM users WHERE id = ?', (user_id,))
        if not cursor.fetchone():
            raise ValueError(f"User with ID {user_id} not found")
        
        # Update username if provided
        if username:
            # Check if new username is already taken by another user
            cursor.execute('SELECT id FROM users WHERE username = ? AND id != ?', (username, user_id))
            if cursor.fetchone():
                raise ValueError(f"Username '{username}' already exists")
            cursor.execute('UPDATE users SET username = ? WHERE id = ?', (username, user_id))
        
        # Update role if provided
        if role:
            if role not in ['admin', 'user']:
                raise ValueError("Role must be 'admin' or 'user'")
            cursor.execute('UPDATE users SET role = ? WHERE id = ?', (role, user_id))

def delete_user(user_id):
    """Delete a user and their sessions"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Check if user exists
        cursor.execute('SELECT id FROM users WHERE id = ?', (user_id,))
        if not cursor.fetchone():
            raise ValueError(f"User with ID {user_id} not found")
        
        # Delete user's sessions first
        cursor.execute('DELETE FROM sessions WHERE user_id = ?', (user_id,))
        
        # Delete user
        cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))

def change_password(user_id, new_password):
    """Change user password"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Check if user exists
        cursor.execute('SELECT id FROM users WHERE id = ?', (user_id,))
        if not cursor.fetchone():
            raise ValueError(f"User with ID {user_id} not found")
        
        password_hash = hash_password(new_password)
        cursor.execute('UPDATE users SET password_hash = ? WHERE id = ?', (password_hash, user_id))

def get_all_sessions():
    """Get all active sessions with user information"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.token, s.expires_at, u.id as user_id, u.username, u.role
            FROM sessions s
            JOIN users u ON s.user_id = u.id
            WHERE s.expires_at > ?
            ORDER BY s.expires_at DESC
        ''', (datetime.now(),))
        
        sessions = []
        for row in cursor.fetchall():
            sessions.append({
                'token': row['token'],
                'user_id': row['user_id'],
                'username': row['username'],
                'role': row['role'],
                'expires_at': row['expires_at']
            })
        return sessions

def revoke_session(token):
    """Revoke a specific session"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM sessions WHERE token = ?', (token,))
        return cursor.rowcount > 0

def revoke_all_user_sessions(user_id):
    """Revoke all sessions for a specific user"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM sessions WHERE user_id = ?', (user_id,))
        return cursor.rowcount

def get_user_stats():
    """Get statistics about users"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Total users
        cursor.execute('SELECT COUNT(*) as count FROM users')
        total_users = cursor.fetchone()['count']
        
        # Admin count
        cursor.execute("SELECT COUNT(*) as count FROM users WHERE role = 'admin'")
        admin_count = cursor.fetchone()['count']
        
        # Active sessions
        cursor.execute('SELECT COUNT(*) as count FROM sessions WHERE expires_at > ?', (datetime.now(),))
        active_sessions = cursor.fetchone()['count']
        
        return {
            'total_users': total_users,
            'admin_users': admin_count,
            'regular_users': total_users - admin_count,
            'active_sessions': active_sessions
        }

# Initialize database on import
init_db()

