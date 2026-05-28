
import requests
import psycopg2
from datetime import datetime

# ─────────────────────────────────────────
# CONFIG
# This is the API we built — in real life
# this would be an external URL like SIT Rioja
# ─────────────────────────────────────────

BASE_URL = "http://127.0.0.1:8000"

# ─────────────────────────────────────────
# EXTRACT — pull data from the API
# ─────────────────────────────────────────

def extract(endpoint: str) -> list:
    """Hit an API endpoint and return the JSON data."""
    url = f"{BASE_URL}/{endpoint}"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        print(f"✅ Extracted {len(data)} records from /{endpoint}")
        return data
    else:
        print(f"❌ Failed to fetch /{endpoint} — status {response.status_code}")
        return []

# ─────────────────────────────────────────
# TRANSFORM — clean/reshape the data
# In real pipelines this is where you
# rename columns, cast types, filter nulls
# ─────────────────────────────────────────

def transform_visitors(records: list) -> list:
    """
    Example transform:
    - parse visit_date string to a real date
    - filter out records with no nationality
    """
    transformed = []
    for r in records:
        if not r.get("nationality"):
            continue  # skip records with no nationality

        transformed.append({
            "region_id": r["region_id"],
            "visit_date": datetime.strptime(r["visit_date"], "%Y-%m-%d").date(),
            "visitor_count": r["visitor_count"],
            "nationality": r["nationality"].strip().upper()  # normalize
        })

    print(f"✅ Transformed {len(transformed)} visitor records")
    return transformed

# ─────────────────────────────────────────
# LOAD — insert into a local staging table
# This simulates what you do in SIT Rioja:
# pull from external API → load into your DB
# ─────────────────────────────────────────

def get_connection():
    return psycopg2.connect(
        dbname="tourism-api",
        user="postgres",        # ← change this
        password="postgres", # ← change this
        host="localhost",
        port=5432
    )

def create_staging_table(conn):
    """Create a staging table to land the data."""
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tourism.visitors_staging (
                id SERIAL PRIMARY KEY,
                region_id INTEGER,
                visit_date DATE,
                visitor_count INTEGER,
                nationality VARCHAR(100),
                loaded_at TIMESTAMP DEFAULT NOW()
            );
        """)
        conn.commit()
    print("✅ Staging table ready")

def load(conn, records: list):
    """Insert transformed records into staging table."""
    with conn.cursor() as cur:
        for r in records:
            cur.execute("""
                INSERT INTO tourism.visitors_staging
                    (region_id, visit_date, visitor_count, nationality)
                VALUES (%s, %s, %s, %s)
            """, (
                r["region_id"],
                r["visit_date"],
                r["visitor_count"],
                r["nationality"]
            ))
        conn.commit()
    print(f"✅ Loaded {len(records)} records into visitors_staging")

# ─────────────────────────────────────────
# PIPELINE — wire it all together
# ─────────────────────────────────────────

def run_pipeline():
    print("\n🚀 Starting pipeline...\n")

    # EXTRACT
    visitors_raw = extract("visitors")

    # TRANSFORM
    visitors_clean = transform_visitors(visitors_raw)

    # LOAD
    conn = get_connection()
    create_staging_table(conn)
    load(conn, visitors_clean)
    conn.close()

    print("\n✅ Pipeline complete.\n")

if __name__ == "__main__":
    run_pipeline()
