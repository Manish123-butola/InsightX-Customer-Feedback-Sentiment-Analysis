import sqlite3

def create_database():
    conn = sqlite3.connect("feedback.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT,
            product_name TEXT,
            review TEXT,
            sentiment TEXT,
            compound REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add rating column to existing databases safely
    cursor.execute("PRAGMA table_info(feedback)")
    columns = [column[1] for column in cursor.fetchall()]

    if "rating" not in columns:
        cursor.execute("""
            ALTER TABLE feedback
            ADD COLUMN rating INTEGER DEFAULT 0
        """)

    conn.commit()
    conn.close()


def save_feedback(
    customer_name,
    product_name,
    review,
    sentiment,
    compound,
    rating=0
):
    conn = sqlite3.connect("feedback.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO feedback
        (customer_name, product_name, review, sentiment, compound, rating)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        customer_name,
        product_name,
        review,
        sentiment,
        compound,
        rating
    ))

    conn.commit()
    conn.close()


def get_feedback():
    conn = sqlite3.connect("feedback.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            customer_name,
            product_name,
            review,
            sentiment,
            compound,
            created_at
        FROM feedback
        ORDER BY id DESC
    """)

    data = cursor.fetchall()

    conn.close()
    return data