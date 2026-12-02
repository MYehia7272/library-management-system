import sqlite3
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel

DB_PATH = "library.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@asynccontextmanager
async def lifespan(app: FastAPI):
    conn = get_conn()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            borrower_name TEXT
        )
        """
    )
    conn.commit()
    conn.close()
    yield


app = FastAPI(title="Library Management System", lifespan=lifespan)


class BookIn(BaseModel):
    title: str
    author: str


@app.get("/")
def home():
    return {"message": "Library Management System is running"}


@app.post("/books", status_code=201)
def add_book(book: BookIn):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO books (title, author) VALUES (?, ?)",
        (book.title, book.author),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM books WHERE id = ?", (cur.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@app.get("/books")
def list_books(q: Optional[str] = None):
    conn = get_conn()
    if q:
        like = f"%{q}%"
        rows = conn.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? ORDER BY id",
            (like, like),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM books ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]
