
import sqlite3
import hashlib
import secrets
import hmac

DB_NAME = "simpla.db"
HASH_ITERATIONS = 310000


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    with get_connection() as conn:

        # User accounts
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Chat history
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id),
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Personal memories
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id),
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Upgrade existing databases if these columns are missing
        for table in ("messages", "memories"):
            columns = [
                row[1]
                for row in conn.execute(
                    f"PRAGMA table_info({table})"
                ).fetchall()
            ]

            if "user_id" not in columns:
                conn.execute(
                    f"ALTER TABLE {table} ADD COLUMN user_id INTEGER REFERENCES users(id)"
                )

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_user
            ON messages(user_id)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_memories_user
            ON memories(user_id)
        """)


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        HASH_ITERATIONS
    ).hex()


def register_user(email, password):
    email = email.strip().lower()

    if "@" not in email or "." not in email:
        raise ValueError("Enter a valid email address.")

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    salt = secrets.token_bytes(16)
    password_hash = hash_password(password, salt)

    try:
        with get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO users (email, password_hash, salt)
                VALUES (?, ?, ?)
                """,
                (email, password_hash, salt.hex())
            )

            return cursor.lastrowid

    except sqlite3.IntegrityError:
        raise ValueError("An account with this email already exists.")


def authenticate_user(email, password):
    email = email.strip().lower()

    with get_connection() as conn:
        user = conn.execute(
            """
            SELECT id, password_hash, salt
            FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

    if user is None:
        return None

    user_id, stored_hash, salt_hex = user

    calculated_hash = hash_password(
        password,
        bytes.fromhex(salt_hex)
    )

    if hmac.compare_digest(calculated_hash, stored_hash):
        return user_id

    return None


# User-specific chat functions

def save_message(user_id, role, content):
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Cannot save an empty message.")

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO messages (user_id, role, content)
            VALUES (?, ?, ?)
            """,
            (user_id, role, content.strip())
        )


def load_messages(user_id):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT role, content
            FROM messages
            WHERE user_id = ?
            ORDER BY id
            """,
            (user_id,)
        ).fetchall()

    return [
        {"role": role, "content": content}
        for role, content in rows
    ]


def clear_messages(user_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM messages WHERE user_id = ?",
            (user_id,)
        )


# User-specific memory functions

def save_memory(user_id, content):
    if not isinstance(content, str):
        return

    content = content.strip()

    if not content:
        return

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO memories (user_id, content)
            VALUES (?, ?)
            """,
            (user_id, content)
        )


def load_memories(user_id):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, content
            FROM memories
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        ).fetchall()

    return [
        {"id": row[0], "content": row[1]}
        for row in rows
    ]


def delete_memory(user_id, memory_id):
    with get_connection() as conn:
        conn.execute(
            """
            DELETE FROM memories
            WHERE id = ? AND user_id = ?
            """,
            (memory_id, user_id)
        )


# Compatibility with the existing app initialization
def initialize_memory():
    initialize_database()
