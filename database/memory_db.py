import sqlite3
import json
from pathlib import Path

# --------------------------------------------------
# 1. DATABASE CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "memory.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# --------------------------------------------------
# 3. CREATE TABLES AND MIGRATE OLD DATABASE
# --------------------------------------------------

def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            memory_type TEXT DEFAULT 'fact',
            event_date TEXT,
            importance INTEGER DEFAULT 3,
            tags TEXT,
            source TEXT DEFAULT 'manual'
        )
    """)

    # Check existing columns
    cursor.execute("PRAGMA table_info(memories)")
    existing_columns = {
        row["name"] for row in cursor.fetchall()
    }

    # Add missing columns without deleting old records
    new_columns = {
        "memory_type": "TEXT DEFAULT 'fact'",
        "event_date": "TEXT",
        "importance": "INTEGER DEFAULT 3",
        "tags": "TEXT",
        "source": "TEXT DEFAULT 'manual'"
    }

    for column_name, column_definition in new_columns.items():
        if column_name not in existing_columns:
            cursor.execute(
                f"ALTER TABLE memories ADD COLUMN "
                f"{column_name} {column_definition}"
            )

    connection.commit()
    connection.close()


# --------------------------------------------------
# 4. ADD PERSONAL MEMORY
# --------------------------------------------------

def add_memory(
    title,
    content,
    category,
    memory_type="fact",
    event_date=None,
    importance=3,
    tags=None,
    source="manual"
):
    if not title or not content:
        raise ValueError("Title and content are required.")

    if not isinstance(importance, int) or not 1 <= importance <= 5:
        raise ValueError("Importance must be an integer from 1 to 5.")

    if isinstance(tags, list):
        tags = json.dumps(tags)

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO memories (
            title,
            content,
            category,
            memory_type,
            event_date,
            importance,
            tags,
            source
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        title,
        content,
        category,
        memory_type,
        event_date,
        importance,
        tags,
        source
    ))

    memory_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return memory_id


# --------------------------------------------------
# 5. SEARCH MEMORIES BY KEYWORD
# --------------------------------------------------

def search_memories(keyword):
    connection = get_connection()
    cursor = connection.cursor()

    search_term = f"%{keyword}%"

    cursor.execute("""
        SELECT *
        FROM memories
        WHERE title LIKE ?
           OR content LIKE ?
           OR category LIKE ?
           OR memory_type LIKE ?
           OR tags LIKE ?
        ORDER BY created_at DESC
        LIMIT 20
    """, (
        search_term,
        search_term,
        search_term,
        search_term,
        search_term
    ))

    results = [dict(row) for row in cursor.fetchall()]

    connection.close()
    return results


# --------------------------------------------------
# 6. GET ALL MEMORIES
# --------------------------------------------------

def get_all_memories():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM memories
        ORDER BY created_at DESC
    """)

    results = [dict(row) for row in cursor.fetchall()]

    connection.close()
    return results


# --------------------------------------------------
# 7. GET MEMORY BY ID
# --------------------------------------------------

def get_memory_by_id(memory_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM memories
        WHERE id = ?
    """, (memory_id,))

    result = cursor.fetchone()

    connection.close()

    return dict(result) if result else None


# --------------------------------------------------
# 8. GET MEMORIES BETWEEN TWO DATES
# --------------------------------------------------

def get_memories_by_date(start_date, end_date):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM memories
        WHERE event_date BETWEEN ? AND ?
        ORDER BY event_date ASC, id ASC
    """, (start_date, end_date))

    results = [dict(row) for row in cursor.fetchall()]

    connection.close()
    return results


# --------------------------------------------------
# 9. GET MEMORIES BY CATEGORY
# --------------------------------------------------

def get_memories_by_category(category):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM memories
        WHERE category LIKE ?
        ORDER BY created_at DESC
    """, (f"%{category}%",))

    results = [dict(row) for row in cursor.fetchall()]

    connection.close()
    return results


# --------------------------------------------------
# 10. GET MEMORIES BY TYPE
# --------------------------------------------------

def get_memories_by_type(memory_type):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM memories
        WHERE memory_type = ?
        ORDER BY event_date DESC, id DESC
    """, (memory_type,))

    results = [dict(row) for row in cursor.fetchall()]

    connection.close()
    return results


# --------------------------------------------------
# 11. GET PERSONAL MEMORY TIMELINE
# --------------------------------------------------

def get_memory_timeline(start_date=None, end_date=None, limit=100):
    connection = get_connection()
    cursor = connection.cursor()

    query = """
        SELECT * FROM (
            SELECT *
            FROM memories
            WHERE 1 = 1
    """

    parameters = []

    if start_date:
        query += " AND COALESCE(event_date, DATE(created_at)) >= ?"
        parameters.append(start_date)

    if end_date:
        query += " AND COALESCE(event_date, DATE(created_at)) <= ?"
        parameters.append(end_date)

    query += """
            ORDER BY COALESCE(event_date, DATE(created_at)) DESC, id DESC
            LIMIT ?
        )
        ORDER BY COALESCE(event_date, DATE(created_at)) ASC, id ASC
    """

    parameters.append(limit)

    cursor.execute(query, parameters)

    results = [dict(row) for row in cursor.fetchall()]

    connection.close()
    return results

# --------------------------------------------------
# 12. CREATE CONVERSATION HISTORY TABLE
# --------------------------------------------------

def create_chat_table():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


# --------------------------------------------------
# 13. SAVE CHAT MESSAGE
# --------------------------------------------------

def save_chat_message(session_id, role, message):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO chat_history (
            session_id,
            role,
            message
        )
        VALUES (?, ?, ?)
    """, (session_id, role, message))

    message_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return message_id


# --------------------------------------------------
# 14. GET CHAT HISTORY
# --------------------------------------------------

def get_chat_history(session_id, limit=10):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, session_id, role, message, created_at
        FROM chat_history
        WHERE session_id = ?
        ORDER BY id DESC
        LIMIT ?
    """, (session_id, limit))

    results = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return list(reversed(results))


# --------------------------------------------------
# 15. GET ALL CHAT HISTORY
# --------------------------------------------------

def get_all_chat_history():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM chat_history
        ORDER BY id ASC
    """)

    results = [dict(row) for row in cursor.fetchall()]

    connection.close()
    return results


# --------------------------------------------------
# 16. CLEAR CHAT HISTORY
# --------------------------------------------------

def clear_chat_history(session_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM chat_history
        WHERE session_id = ?
    """, (session_id,))

    deleted_count = cursor.rowcount

    connection.commit()
    connection.close()

    return deleted_count


# --------------------------------------------------
# 17. INITIALIZE DATABASE
# --------------------------------------------------

def initialize_database():
    create_tables()
    create_chat_table()

    print("Database initialized successfully!")
    print("Personal memory table: Ready")
    print("Conversation history table: Ready")
    print("Memory schema migration: Complete")
    print("Time-based search functions: Ready")
    print("Personal timeline function: Ready")


# --------------------------------------------------
# 18. RUN DATABASE INITIALIZATION
# --------------------------------------------------

if __name__ == "__main__":
    initialize_database()
