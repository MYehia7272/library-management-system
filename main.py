import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI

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


@app.get("/")
def home():
    return {"message": "Library Management System is running"}
