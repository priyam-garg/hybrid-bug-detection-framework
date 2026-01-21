"""
Database models and operations for Bug Detection Framework
"""
import sqlite3
import json
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import os

DB_PATH = 'bug_detection.db'

class Database:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT,
                role TEXT DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        ''')
        
        # Analysis Results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analysis_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                analysis_type TEXT NOT NULL,
                filename TEXT,
                code TEXT,
                results TEXT,
                issue_count INTEGER DEFAULT 0,
                critical_count INTEGER DEFAULT 0,
                warning_count INTEGER DEFAULT 0,
                info_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_token TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_id ON analysis_results(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_analysis_type ON analysis_results(analysis_type)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_session_token ON sessions(session_token)')
        
        conn.commit()
        conn.close()
        
        # Initialize default users if they don't exist
        self.init_default_users()
    
    def init_default_users(self):
        """Initialize default users"""
        default_users = [
            ('admin', 'admin123', 'admin@example.com', 'admin'),
            ('user', 'user123', 'user@example.com', 'user'),
            ('teacher', 'teacher123', 'teacher@example.com', 'teacher')
        ]
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        for username, password, email, role in default_users:
            cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
            if not cursor.fetchone():
                password_hash = generate_password_hash(password)
                cursor.execute('''
                    INSERT INTO users (username, password_hash, email, role)
                    VALUES (?, ?, ?, ?)
                ''', (username, password_hash, email, role))
        
        conn.commit()
        conn.close()
    
    # User operations
    def authenticate_user(self, username, password):
        """Authenticate user and return user data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        
        if user and check_password_hash(user['password_hash'], password):
            # Update last login
            cursor.execute('''
                UPDATE users SET last_login = ? WHERE id = ?
            ''', (datetime.now().isoformat(), user['id']))
            conn.commit()
            
            user_dict = dict(user)
            conn.close()
            return user_dict
        
        conn.close()
        return None
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    
    def create_user(self, username, password, email=None, role='user'):
        """Create a new user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            password_hash = generate_password_hash(password)
            cursor.execute('''
                INSERT INTO users (username, password_hash, email, role)
                VALUES (?, ?, ?, ?)
            ''', (username, password_hash, email, role))
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return user_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    # Analysis Results operations
    def save_analysis_result(self, user_id, analysis_type, filename, code, results):
        """Save analysis results to database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Count issues by severity
        issue_count = len(results) if isinstance(results, list) else 0
        critical_count = sum(1 for r in results if r.get('severity') == 'critical') if isinstance(results, list) else 0
        warning_count = sum(1 for r in results if r.get('severity') == 'warning') if isinstance(results, list) else 0
        info_count = sum(1 for r in results if r.get('severity') == 'info') if isinstance(results, list) else 0
        
        cursor.execute('''
            INSERT INTO analysis_results 
            (user_id, analysis_type, filename, code, results, issue_count, critical_count, warning_count, info_count)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            analysis_type,
            filename,
            code[:10000] if code else None,  # Limit code size
            json.dumps(results),
            issue_count,
            critical_count,
            warning_count,
            info_count
        ))
        
        result_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return result_id
    
    def get_user_analysis_results(self, user_id, analysis_type=None, limit=50):
        """Get analysis results for a user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if analysis_type:
            cursor.execute('''
                SELECT * FROM analysis_results 
                WHERE user_id = ? AND analysis_type = ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (user_id, analysis_type, limit))
        else:
            cursor.execute('''
                SELECT * FROM analysis_results 
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (user_id, limit))
        
        results = []
        for row in cursor.fetchall():
            result = dict(row)
            result['results'] = json.loads(result['results'])
            results.append(result)
        
        conn.close()
        return results
    
    def get_analysis_result_by_id(self, result_id):
        """Get a specific analysis result by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM analysis_results WHERE id = ?', (result_id,))
        row = cursor.fetchone()
        
        if row:
            result = dict(row)
            result['results'] = json.loads(result['results'])
            conn.close()
            return result
        
        conn.close()
        return None
    
    def delete_analysis_result(self, result_id, user_id):
        """Delete an analysis result (only by owner)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            DELETE FROM analysis_results 
            WHERE id = ? AND user_id = ?
        ''', (result_id, user_id))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted
    
    def get_statistics(self, user_id=None):
        """Get statistics about analyses"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if user_id:
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_analyses,
                    SUM(issue_count) as total_issues,
                    SUM(critical_count) as total_critical,
                    SUM(warning_count) as total_warning,
                    SUM(info_count) as total_info
                FROM analysis_results
                WHERE user_id = ?
            ''', (user_id,))
        else:
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_analyses,
                    SUM(issue_count) as total_issues,
                    SUM(critical_count) as total_critical,
                    SUM(warning_count) as total_warning,
                    SUM(info_count) as total_info
                FROM analysis_results
            ''')
        
        stats = dict(cursor.fetchone())
        conn.close()
        return stats

# Global database instance
db = Database()

