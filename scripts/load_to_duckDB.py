import duckdb
import os

CSV_PATH = "data/events.csv"
DB_PATH = "data/clickstream.db"

if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(f"Could not find {CSV_PATH}. Run generate_data.py first.")

# Connect to (or create) the DuckDB database
con = duckdb.connect(DB_PATH)

# Load CSV into a table named 'events' (replacing if it already exists)
con.execute(f"""
    CREATE OR REPLACE TABLE events AS
    SELECT
        event_id,
        user_id,
        session_id,
        CAST(event_time AS TIMESTAMP) AS event_time,
        event_type,
        product_id,
        category,
        CAST(price AS DOUBLE) AS price,
        device,
        traffic_source,
        ab_group
    FROM read_csv_auto('{CSV_PATH}');
""")

print(f"Loaded {CSV_PATH} into {DB_PATH} (table: events)\n")
print("--- Data Quality Checks ---")

# 1. Total rows, unique users, and unique sessions
summary = con.execute("""
    SELECT
        COUNT(*) AS total_events,
        COUNT(DISTINCT user_id) AS unique_users,
        COUNT(DISTINCT session_id) AS unique_sessions,
        MIN(event_time) AS first_event,
        MAX(event_time) AS last_event
    FROM events;
""").fetchone()

print(f"Total Events:    {summary[0]:,}")
print(f"Unique Users:    {summary[1]:,}")
print(f"Unique Sessions: {summary[2]:,}")
print(f"Date Range:      {summary[3]} to {summary[4]}")

# 2. Check for NULL timestamps or invalid/negative prices
null_ts = con.execute("SELECT COUNT(*) FROM events WHERE event_time IS NULL;").fetchone()[0]
bad_prices = con.execute("SELECT COUNT(*) FROM events WHERE price IS NULL OR price <= 0;").fetchone()[0]
dup_events = con.execute("""
    SELECT COUNT(*) - COUNT(DISTINCT event_id) FROM events;
""").fetchone()[0]

print(f"\nNULL Timestamps:       {null_ts}")
print(f"Invalid Prices (<= 0): {bad_prices}")
print(f"Duplicate event_ids:   {dup_events}")

# 3. Verify event_type values
valid_stages = con.execute("""
    SELECT event_type, COUNT(*) AS cnt
    FROM events
    GROUP BY event_type
    ORDER BY cnt DESC;
""").fetchall()

print("\nEvent counts by stage:")
for stage, cnt in valid_stages:
    print(f"  {stage:<15} {cnt:,}")

con.close()