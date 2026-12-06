
import sqlite3

DB_NAME = "simpla.db"


def initialize_database():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_message(role, content):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "INSERT INTO messages (role, content) VALUES (?, ?)",
            (role, content)
        )


def load_messages():
    with sqlite3.connect(DB_NAME) as conn:
        rows = conn.execute(
            "SELECT role, content FROM messages ORDER BY id"
        ).fetchall()

    return [
        {"role": role, "content": content}
        for role, content in rows
    ]


def clear_messages():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("DELETE FROM messages")

def initialize_memory():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_memory(content):
    content = content.strip()

    if not content:
        return

    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "INSERT INTO memories (content) VALUES (?)",
            (content,)
        )


def load_memories():
    with sqlite3.connect(DB_NAME) as conn:
        rows = conn.execute(
            "SELECT id, content FROM memories ORDER BY id DESC"
        ).fetchall()

    return [
        {"id": row[0], "content": row[1]}
        for row in rows
    ]


def delete_memory(memory_id):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "DELETE FROM memories WHERE id = ?",
            (memory_id,)
        )

def initialize_memory():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)



def save_message(role, content):

    if not isinstance(content, str) or not content.strip():
        raise ValueError(
            "Cannot save an empty message."
        )

    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "INSERT INTO messages (role, content) VALUES (?, ?)",
            (role, content.strip())
        )



def load_memories():
    with sqlite3.connect(DB_NAME) as conn:
        rows = conn.execute(
            "SELECT id, content FROM memories ORDER BY id DESC"
        ).fetchall()

    return [
        {"id": row[0], "content": row[1]}
        for row in rows
    ]


def delete_memory(memory_id):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "DELETE FROM memories WHERE id = ?",
            (memory_id,)
        )

def initialize_memory():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_memory(content):
    content = content.strip()

    if not content:
        return

    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "INSERT INTO memories (content) VALUES (?)",
            (content,)
        )


def load_memories():
    with sqlite3.connect(DB_NAME) as conn:
        rows = conn.execute(
            "SELECT id, content FROM memories ORDER BY id DESC"
        ).fetchall()

    return [
        {"id": row[0], "content": row[1]}
        for row in rows
    ]


def delete_memory(memory_id):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "DELETE FROM memories WHERE id = ?",
            (memory_id,)
        )
