import sqlite3
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException
from pathlib import Path

from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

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
    title: str = Field(min_length=1)
    author: str = Field(min_length=1)


class BorrowIn(BaseModel):
    borrower_name: str = Field(min_length=1)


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


@app.post("/books/{book_id}/borrow")
def borrow_book(book_id: int, body: BorrowIn):
    conn = get_conn()
    row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Book not found")
    if row["borrower_name"] is not None:
        conn.close()
        raise HTTPException(status_code=409, detail="Book is already borrowed")
    conn.execute(
        "UPDATE books SET borrower_name = ? WHERE id = ?",
        (body.borrower_name, book_id),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    conn.close()
    return dict(row)


@app.post("/books/{book_id}/return")
def return_book(book_id: int):
    conn = get_conn()
    row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Book not found")
    if row["borrower_name"] is None:
        conn.close()
        raise HTTPException(status_code=409, detail="Book is not borrowed")
    conn.execute("UPDATE books SET borrower_name = NULL WHERE id = ?", (book_id,))
    conn.commit()
    row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    conn.close()
    return dict(row)


@app.get("/ui", response_class=HTMLResponse)
def ui():
    return (Path(__file__).parent / "static" / "index.html").read_text(encoding="utf-8")
