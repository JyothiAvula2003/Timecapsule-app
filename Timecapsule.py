from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import date
import sqlite3
from pathlib import Path

app = FastAPI(title="TimeCapsule API")

# Database location
DATABASE = Path(__file__).resolve().parent / "timecapsule.db"


# Connect to database
def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def create_database():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS letters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            open_date TEXT NOT NULL,
            created_date TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


create_database()


# Letter input model
class Letter(BaseModel):
    title: str
    message: str
    open_date: date


# Home API
@app.get("/")
def home():

    return {
        "message": "Welcome to TimeCapsule 💌"
    }


# Create a new letter
@app.post("/letters")
def create_letter(letter: Letter):

    if not letter.title.strip():
        raise HTTPException(
            status_code=400,
            detail="Letter title cannot be empty"
        )

    if not letter.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Letter message cannot be empty"
        )

    if letter.open_date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Opening date cannot be in the past"
        )

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO letters
        (title, message, open_date, created_date)
        VALUES (?, ?, ?, ?)
    """, (
        letter.title,
        letter.message,
        letter.open_date.isoformat(),
        date.today().isoformat()
    ))

    conn.commit()
    letter_id = cursor.lastrowid
    conn.close()

    return {
        "message": "Your future letter is sealed! 💗",
        "letter_id": letter_id
    }


# Get all letters (without revealing messages)
@app.get("/letters")
def get_letters():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title, open_date, created_date
        FROM letters
        ORDER BY open_date ASC
    """)

    rows = cursor.fetchall()
    conn.close()

    today = date.today()

    result = []

    for row in rows:

        opening_date = date.fromisoformat(row["open_date"])

        if opening_date <= today:
            status = "Unlocked"
            days_left = 0
        else:
            status = "Locked"
            days_left = (opening_date - today).days

        result.append({
            "id": row["id"],
            "title": row["title"],
            "open_date": row["open_date"],
            "created_date": row["created_date"],
            "status": status,
            "days_left": days_left
        })

    return result


# Open a letter
@app.get("/letters/{letter_id}")
def open_letter(letter_id: int):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM letters WHERE id = ?",
        (letter_id,)
    )

    letter = cursor.fetchone()
    conn.close()

    if letter is None:
        raise HTTPException(
            status_code=404,
            detail="Letter not found"
        )

    opening_date = date.fromisoformat(letter["open_date"])

    if date.today() < opening_date:
        raise HTTPException(
            status_code=403,
            detail="This letter is still sealed! 💌"
        )

    return {
        "id": letter["id"],
        "title": letter["title"],
        "message": letter["message"],
        "open_date": letter["open_date"],
        "created_date": letter["created_date"]
    }


# Delete a letter
@app.delete("/letters/{letter_id}")
def delete_letter(letter_id: int):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM letters WHERE id = ?",
        (letter_id,)
    )

    deleted = cursor.rowcount

    conn.commit()
    conn.close()

    if deleted == 0:
        raise HTTPException(
            status_code=404,
            detail="Letter not found"
        )

    return {
        "message": "Letter deleted successfully!"
    }


# Dashboard statistics
@app.get("/stats")
def get_stats():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM letters")
    total = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM letters
        WHERE open_date <= ?
    """, (date.today().isoformat(),))

    unlocked = cursor.fetchone()[0]

    locked = total - unlocked

    conn.close()

    return {
        "total_letters": total,
        "locked_letters": locked,
        "unlocked_letters": unlocked
    }
