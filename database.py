import sqlite3

def create_database():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # Prediction history table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        marital_status TEXT,
        employment_type TEXT,
        annual_income REAL,
        monthly_income REAL,
        savings_balance REAL,
        existing_loans INTEGER,
        debt_amount REAL,
        emi_amount REAL,
        credit_utilization REAL,
        number_of_credit_cards INTEGER,
        payment_history TEXT,
        late_payments INTEGER,
        credit_score INTEGER,
        risk_percentage REAL,
        approval_probability REAL,
        credit_status TEXT,
        loan_recommendation TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

    print("Database and tables created successfully.")

if __name__ == "__main__":
    create_database()