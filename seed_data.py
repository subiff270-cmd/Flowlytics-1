"""
seed_data.py – populate the database with a demo user and sample expenses.
Run: python seed_data.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from database.db import init_db, get_connection
from services.auth_service import hash_password
from datetime import datetime, timedelta
import random

CATEGORIES = ["Food", "Travel", "Bills", "Shopping", "Health", "Others"]

SAMPLE_EXPENSES = [
    # Current month
    ("Food",     1200, "Weekly groceries – Big Basket"),
    ("Travel",   4500, "Weekend trip to Coorg"),
    ("Bills",    2200, "Electricity bill – TNEB"),
    ("Shopping", 3800, "New sneakers – Nike"),
    ("Health",    600, "Pharmacy – vitamins & supplements"),
    ("Food",      950, "Dinner at Avartana"),
    ("Bills",    1800, "Internet + mobile recharge"),
    ("Shopping", 2500, "Amazon household items"),
    ("Food",      780, "Zomato & Swiggy orders"),
    ("Health",   1500, "Doctor consultation – Apollo"),
    ("Travel",   3200, "Ola & Uber cabs"),
    ("Others",    450, "Stationery & misc"),
    # Last month
    ("Food",     1100, "Weekly groceries"),
    ("Shopping", 3500, "Flipkart Big Billion Days"),
    ("Bills",    2000, "Electricity + water bill"),
    ("Travel",   5500, "IndiGo flight – Mumbai"),
    ("Food",      900, "Office lunches"),
    ("Health",   1200, "Cult.fit gym membership"),
    ("Others",    300, "Parking fees"),
    ("Shopping", 1800, "Books – Amazon"),
    # Two months ago
    ("Food",     2100, "Groceries + restaurant"),
    ("Travel",   1500, "Monthly metro pass"),
    ("Bills",    2400, "Quarterly broadband"),
    ("Shopping", 4200, "New headphones – Sony"),
    ("Health",    800, "Annual health check-up"),
]


def seed():
    init_db()
    conn = get_connection()

    # Create demo user
    existing = conn.execute("SELECT id FROM users WHERE email='demo@flowlytics.app'").fetchone()
    if existing:
        user_id = existing["id"]
        print("ℹ️  Demo user already exists, skipping user creation.")
    else:
        hashed = hash_password("demo1234")
        cursor = conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            ("Arjun Sharma", "demo@flowlytics.app", hashed),
        )
        conn.commit()
        user_id = cursor.lastrowid
        print(f"✅  Created demo user (id={user_id})  email=demo@flowlytics.app  password=demo1234")

    # Insert expenses spread across last 3 months
    now = datetime.now()
    inserted = 0
    for i, (cat, amount, desc) in enumerate(SAMPLE_EXPENSES):
        # Spread: first 12 = current month, next 8 = last month, rest = 2 months ago
        if i < 12:
            delta_months = 0
        elif i < 20:
            delta_months = 1
        else:
            delta_months = 2

        base = now.replace(day=1) - timedelta(days=delta_months * 30)
        day = random.randint(1, 25)
        try:
            expense_date = base.replace(day=day).strftime("%Y-%m-%d")
        except ValueError:
            expense_date = base.strftime("%Y-%m-%d")

        conn.execute(
            "INSERT INTO expenses (user_id, amount, category, description, date) VALUES (?,?,?,?,?)",
            (user_id, amount, cat, desc, expense_date),
        )
        inserted += 1

    conn.commit()
    conn.close()
    print(f"✅  Inserted {inserted} sample expenses.")
    print("\n🚀  Ready! Start the backend with:  uvicorn main:app --reload")
    print("     Demo credentials:  demo@flowlytics.app  /  demo1234")


if __name__ == "__main__":
    seed()
