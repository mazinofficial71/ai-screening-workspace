import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage.db")

def get_db_connection():
    """Establishes a clean, self-contained connection instance to our portable data file."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    # Return rows as dictionaries for easier data manipulation in Pandas
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database():
    """Builds historical logging tracking tables if missing inside the workspace directory."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS evaluation_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_name TEXT NOT NULL,
        alignment_score TEXT NOT NULL,
        numeric_score INTEGER NOT NULL,
        is_valid_resume INTEGER NOT NULL,
        evaluation_summary TEXT,
        skills_detected TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    conn.close()

def save_evaluation_record(name, display_score, numeric_score, is_valid, summary, skills_list):
    """Persists enriched candidate evaluation arrays inside our storage log layer."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Flatten array string parameters safely for SQLite storage
    skills_string = ", ".join(skills_list) if isinstance(skills_list, list) else str(skills_list)
    valid_flag = 1 if is_valid else 0
    
    query = """
    INSERT INTO evaluation_history (candidate_name, alignment_score, numeric_score, is_valid_resume, evaluation_summary, skills_detected) 
    VALUES (?, ?, ?, ?, ?, ?)
    """
    
    cursor.execute(query, (name, display_score, int(numeric_score), valid_flag, summary, skills_string))
    conn.commit()
    conn.close()

def fetch_all_history():
    """Retrieves logged database records sorted chronologically for interactive grids."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT candidate_name, alignment_score, numeric_score, evaluation_summary, skills_detected, created_at 
            FROM evaluation_history 
            ORDER BY created_at DESC
        """)
        rows = cursor.fetchall()
        conn.close()
        
        # Convert SQLite row dictionary types into native Python formats cleanly
        return [dict(row) for row in rows]
    except Exception as e:
        return []

# Run structure setup checks instantly on module compilation
initialize_database()