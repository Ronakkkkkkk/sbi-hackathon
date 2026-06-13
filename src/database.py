import sqlite3
import pandas as pd
import random
from datetime import datetime, timedelta
import os

# Calculate absolute directory paths dynamically based on this file's position
# __file__ is 'C:\Projects\sbi hackathon\src\database.py'
# One dirname up is 'src', two dirnames up is 'sbi hackathon' (the root)
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT_DIR, 'data')
DB_PATH = os.path.join(DATA_DIR, 'sbi_mock_data.db')

def init_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            name TEXT,
            age INTEGER,
            occupation TEXT,
            avg_balance REAL,
            preferred_language TEXT,
            digital_adoption_score INTEGER
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date TEXT,
            category TEXT,
            amount REAL,
            type TEXT,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')

    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        users = [
            (101, 'Aarav Sharma', 22, 'Student', 4500.00, 'Hindi', 3),
            (102, 'Priya Nair', 29, 'Software Engineer', 185000.00, 'English', 9),
            (103, 'Rohan Das', 58, 'Retiree', 1200000.00, 'Bengali', 2)
        ]
        cursor.executemany("INSERT INTO users VALUES (?, ?, ?, ?, ?, ?, ?)", users)
        
        categories = ['Food', 'Rent', 'UPI Transfer', 'Salary', 'Investment', 'Shopping', 'Utility Bill']
        start_date = datetime.now() - timedelta(days=30)
        
        transactions = []
        for user_id in [101, 102, 103]:
            if user_id == 101:
                transactions.append((user_id, start_date.strftime('%Y-%m-%d'), 'Pocket Money', 10000.0, 'CREDIT'))
            elif user_id == 102:
                transactions.append((user_id, start_date.strftime('%Y-%m-%d'), 'Salary', 150000.0, 'CREDIT'))
            elif user_id == 103:
                transactions.append((user_id, start_date.strftime('%Y-%m-%d'), 'Pension', 50000.0, 'CREDIT'))

            for i in range(25):
                tx_date = start_date + timedelta(days=random.randint(1, 29))
                category = random.choice(categories)
                if category in ['Salary', 'Pocket Money', 'Pension']: 
                    category = 'Food'
                
                amount = round(random.uniform(100, 5000), 2)
                if user_id == 101: amount = round(random.uniform(50, 800), 2)
                
                transactions.append((user_id, tx_date.strftime('%Y-%m-%d'), category, amount, 'DEBIT'))
                
        cursor.executemany("INSERT INTO transactions (user_id, date, category, amount, type) VALUES (?, ?, ?, ?, ?)", transactions)
        
    conn.commit()
    conn.close()

def get_user_profile(user_id):
    # Uses absolute database path context safely
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(f"SELECT * FROM users WHERE user_id = {user_id}", conn)
    conn.close()
    return df.to_dict(orient='records')[0] if not df.empty else None

def get_user_transactions(user_id):
    # Uses absolute database path context safely
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(f"SELECT * FROM transactions WHERE user_id = {user_id} ORDER BY date DESC", conn)
    conn.close()
    return df

if __name__ == "__main__":
    init_db()
    print("Database successfully initialized with absolute path parameters!")