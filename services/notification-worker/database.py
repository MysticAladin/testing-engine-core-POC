"""Database models for notification worker"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

# Use SQLite if PostgreSQL URL not provided
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./event_enrollment.db")

# Add check_same_thread=False for SQLite
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
