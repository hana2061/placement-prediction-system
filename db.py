import sqlite3
from datetime import datetime

DB_FILE = "placement_prediction.db"

def get_connection():
    """Establishes connection to the SQLite database and enables foreign key constraints."""
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON;")
    # Return rows as dictionary-like objects for easier readability
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    """Creates the user, student_details, and prediction_history tables if they do not exist."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. User Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user (
        user_id TEXT PRIMARY KEY,
        password TEXT NOT NULL,
        category TEXT NOT NULL CHECK(category IN ('admin', 'student'))
    );
    """)
    
    # 2. Student Details Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS student_details (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roll_no TEXT NOT NULL UNIQUE,
        user_id TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        cgpa REAL NOT NULL,
        internships INTEGER NOT NULL,
        projects INTEGER NOT NULL,
        certifications INTEGER NOT NULL,
        aptitude_score INTEGER NOT NULL,
        programming_skill REAL NOT NULL,
        ssc_marks REAL NOT NULL,
        hsc_marks REAL NOT NULL,
        FOREIGN KEY (user_id) REFERENCES user (user_id) ON DELETE CASCADE
    );
    """)
    
    # 3. Prediction History Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS prediction_history (
        prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
        roll_no TEXT NOT NULL,
        placement_probability REAL NOT NULL,
        predicted_at TEXT NOT NULL,
        FOREIGN KEY (roll_no) REFERENCES student_details (roll_no) ON DELETE CASCADE
    );
    """)
    
    conn.commit()
    conn.close()

def create_admin():
    """Initializes the single Administrator account if it does not already exist."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Check if admin already exists
    cursor.execute("SELECT * FROM user WHERE user_id = 'admin'")
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO user (user_id, password, category) VALUES (?, ?, ?)",
            ("admin", "admin123", "admin")
        )
        conn.commit()
        
    conn.close()

def verify_login(user_id, password):
    """
    Verifies credentials against the user table.
    Returns the user's category ('admin' or 'student') if successful, else None.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT category FROM user WHERE user_id = ? AND password = ?",
        (user_id, password)
    )
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return row['category']
    return None

def create_student(roll_no, user_id, password, name, cgpa, internships, projects, certifications, aptitude_score, programming_skill, ssc_marks, hsc_marks):
    """
    Creates a student account by inserting a user credential record and a profile record.
    Executed inside a transaction. Returns (True, message) or (False, error_message).
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # Check if user_id or roll_no already exists
        cursor.execute("SELECT user_id FROM user WHERE user_id = ?", (user_id,))
        if cursor.fetchone():
            return False, f"User ID '{user_id}' already exists."
            
        cursor.execute("SELECT roll_no FROM student_details WHERE roll_no = ?", (roll_no,))
        if cursor.fetchone():
            return False, f"Roll Number '{roll_no}' already exists."

        # Insert User credentials
        cursor.execute(
            "INSERT INTO user (user_id, password, category) VALUES (?, ?, 'student')",
            (user_id, password)
        )
        
        # Insert Student profile details
        cursor.execute("""
            INSERT INTO student_details (
                roll_no, user_id, name, cgpa, internships, projects, 
                certifications, aptitude_score, programming_skill, ssc_marks, hsc_marks
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            roll_no, user_id, name, float(cgpa), int(internships), int(projects),
            int(certifications), int(aptitude_score), float(programming_skill),
            float(ssc_marks), float(hsc_marks)
        ))
        
        conn.commit()
        return True, "Student account created successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Database error: {str(e)}"
    finally:
        conn.close()

def get_student(user_id):
    """Retrieves the profile details of a student by user_id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student_details WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None

def get_all_students():
    """Retrieves all registered students in the system."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student_details ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def delete_student(user_id):
    """
    Deletes the student user, which cascade deletes their profile and prediction history.
    Enclosed in a transaction. Returns (True, message) or (False, error_message).
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # Verify student exists
        cursor.execute("SELECT roll_no FROM student_details WHERE user_id = ?", (user_id,))
        student = cursor.fetchone()
        if not student:
            return False, "Student not found."
        
        roll_no = student['roll_no']
        
        # Explicit delete to guarantee database integrity
        cursor.execute("DELETE FROM prediction_history WHERE roll_no = ?", (roll_no,))
        cursor.execute("DELETE FROM student_details WHERE user_id = ?", (user_id,))
        cursor.execute("DELETE FROM user WHERE user_id = ?", (user_id,))
        
        conn.commit()
        return True, "Student account deleted successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Database error: {str(e)}"
    finally:
        conn.close()

def add_prediction(roll_no, placement_probability):
    """Adds a prediction record to the prediction history."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        now_str = datetime.now().strftime("%d %b %Y, %I:%M %p")
        cursor.execute(
            "INSERT INTO prediction_history (roll_no, placement_probability, predicted_at) VALUES (?, ?, ?)",
            (roll_no, float(placement_probability), now_str)
        )
        conn.commit()
        return True
    except Exception as e:
        print(f"Error adding prediction: {e}")
        return False
    finally:
        conn.close()

def get_prediction_history(roll_no):
    """Retrieves prediction history for a given student roll_no, ordered by prediction ID descending (newest first)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM prediction_history WHERE roll_no = ? ORDER BY prediction_id DESC",
        (roll_no,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def update_student_features(user_id, cgpa, internships, projects, certifications, aptitude_score, programming_skill, ssc_marks, hsc_marks):
    """Updates a student's profile/model features in the database."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE student_details
            SET cgpa = ?, internships = ?, projects = ?, certifications = ?,
                aptitude_score = ?, programming_skill = ?, ssc_marks = ?, hsc_marks = ?
            WHERE user_id = ?
        """, (
            float(cgpa), int(internships), int(projects), int(certifications),
            int(aptitude_score), float(programming_skill), float(ssc_marks), float(hsc_marks),
            user_id
        ))
        conn.commit()
        return True, "Profile features updated successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Database error: {str(e)}"
    finally:
        conn.close()
