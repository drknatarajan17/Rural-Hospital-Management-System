"""
database.py
Database layer for Rural Hospital Management System
"""

import sqlite3

DB_NAME = "hospital.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS patients(
        patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        phone TEXT,
        address TEXT,
        blood_group TEXT,
        disease TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS doctors(
        doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_name TEXT NOT NULL,
        specialization TEXT,
        phone TEXT,
        email TEXT,
        availability TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS appointments(
        appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT,
        doctor_name TEXT,
        appointment_date TEXT,
        appointment_time TEXT,
        status TEXT DEFAULT 'Scheduled'
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS pharmacy(
        medicine_id INTEGER PRIMARY KEY AUTOINCREMENT,
        medicine_name TEXT,
        quantity INTEGER,
        price REAL,
        expiry_date TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS laboratory(
        test_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT,
        test_name TEXT,
        result TEXT,
        report_date TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS billing(
        bill_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT,
        consultation_fee REAL,
        lab_fee REAL,
        medicine_fee REAL,
        total_amount REAL,
        payment_status TEXT
    )
    """)

    conn.commit()
    conn.close()


# ---------- Patient Helpers ----------

def add_patient(full_name, age, gender, phone, address, blood_group, disease):
    conn = get_connection()
    conn.execute("""
    INSERT INTO patients
    (full_name, age, gender, phone, address, blood_group, disease)
    VALUES (?,?,?,?,?,?,?)
    """, (full_name, age, gender, phone, address, blood_group, disease))
    conn.commit()
    conn.close()


def get_patients():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM patients ORDER BY patient_id DESC").fetchall()
    conn.close()
    return rows


if __name__ == "__main__":
    create_tables()
    print("Database and tables created successfully.")
