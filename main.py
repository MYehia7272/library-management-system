import sqlite3
from contextlib import asynccontextmanager, closing
from pathlib import Path

from fastapi import FastAPI

DB_PATH = Path(__file__).with_name("library.db")


@asynccontextmanager
async def lifespan(app: FastAPI):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                borrower_name TEXT
            )
        """)
        conn.commit()
    yield


app = FastAPI(title="Library Management System", lifespan=lifespan)


@app.get("/")
def home():
    return {"message": "Library Management System is running"}