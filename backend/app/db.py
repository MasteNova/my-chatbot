"""
Database connection helpers for the Ask Mastewal backend.
"""

from __future__ import annotations

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

# Load backend/.env if present
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


# --- Config ---------------------------------------------------------------

DATABASE_URL = os.getenv("DATABASE_URL") or os.getenv("NEON_DATABASE_URL", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "ask_mastewal")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")


def get_connection() -> psycopg.Connection:
    """
    Open a connection to the ask_mastewal database and register
    the pgvector type adapter. Prefers DATABASE_URL / NEON_DATABASE_URL.
    """
    if DATABASE_URL:
        conn = psycopg.connect(DATABASE_URL, connect_timeout=10)
    else:
        conn = psycopg.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            connect_timeout=10,
        )
    register_vector(conn)
    return conn