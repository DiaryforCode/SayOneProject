# app/db.py
import os
from sqlmodel import create_engine, SQLModel, Session
from typing import Generator

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./killstack.db")

connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    # required for SQLite + multithreaded uvicorn reload
    connect_args = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, echo=False, connect_args=connect_args)

def init_db() -> None:
    SQLModel.metadata.create_all(engine)

def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
