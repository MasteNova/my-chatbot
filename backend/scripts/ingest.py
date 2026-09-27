"""
Ingest the embedded chunks from data/embeddings.json into PostgreSQL.

Reads the JSON file produced by scripts/embedder.py and inserts each record
into the `chunks` table. Safe to re-run: clears the table first.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.db import get_connection


# --- Config ---------------------------------------------------------------

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
EMBEDDINGS_FILE = DATA_DIR / "embeddings.json"


# --- Main -----------------------------------------------------------------

def main() -> None:
    records = json.loads(EMBEDDINGS_FILE.read_text(encoding="utf-8"))
    print(f"Loaded {len(records)} records from {EMBEDDINGS_FILE}")

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            # Clear existing rows (safe re-run)
            cur.execute("TRUNCATE TABLE chunks RESTART IDENTITY;")
            print("Cleared existing rows.")

            # Insert records one by one (small dataset; simple loop)
            for i, rec in enumerate(records, start=1):
                cur.execute(
                    """
                    INSERT INTO chunks (source, heading, subheading, text, embedding)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        rec["source"],
                        rec["heading"],
                        rec.get("subheading"),
                        rec["text"],
                        rec["embedding"],
                    ),
                )
                if i % 10 == 0 or i == len(records):
                    print(f"  inserted {i}/{len(records)}")

        conn.commit()
        print(f"\nInserted {len(records)} rows into chunks.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
    