"""
Ingest embeddings from data/embeddings.json into a remote PostgreSQL
(Neon) database.

Reads the Neon connection string from the NEON_DATABASE_URL environment
variable. Never hardcode the URL.

Usage:
    $env:NEON_DATABASE_URL = "postgresql://..."
    python scripts/ingest_neon.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import psycopg
from pgvector.psycopg import register_vector


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
EMBEDDINGS_FILE = DATA_DIR / "embeddings.json"


def main() -> None:
    url = os.getenv("NEON_DATABASE_URL")
    if not url:
        print("ERROR: NEON_DATABASE_URL is not set.")
        print("Run: $env:NEON_DATABASE_URL = 'postgresql://...'")
        sys.exit(1)

    records = json.loads(EMBEDDINGS_FILE.read_text(encoding="utf-8"))
    print(f"Loaded {len(records)} records.")

    with psycopg.connect(url) as conn:
        register_vector(conn)
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE chunks RESTART IDENTITY;")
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
                if i % 20 == 0 or i == len(records):
                    print(f"  inserted {i}/{len(records)}")
        conn.commit()

    print(f"Done. {len(records)} rows inserted into Neon.")


if __name__ == "__main__":
    main()