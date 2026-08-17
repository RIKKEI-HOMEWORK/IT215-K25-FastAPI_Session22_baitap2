import sqlite3

DATABASE = "medcare.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS medical_staff (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('doctor', 'pharmacist'))
        )
    """)

    conn.commit()
    conn.close()


def find_user(username: str):
    conn = get_db()

    user = conn.execute(
        """
        SELECT id, username, hashed_password, role
        FROM medical_staff
        WHERE username = ?
        """,
        (username,)
    ).fetchone()

    conn.close()

    return user


def create_user(username: str, hashed_password: str, role: str):
    conn = get_db()

    cursor = conn.execute(
        """
        INSERT INTO medical_staff
        (username, hashed_password, role)
        VALUES (?, ?, ?)
        """,
        (username, hashed_password, role)
    )

    conn.commit()

    user_id = cursor.lastrowid

    conn.close()

    return user_id