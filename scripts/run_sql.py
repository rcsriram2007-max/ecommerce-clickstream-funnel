import duckdb

con = duckdb.connect("data/clickstream.db")

with open("sql/funnel_analysis.sql", "r") as f:
    sql_script = f.read()

queries = [q.strip() for q in sql_script.split(";") if q.strip()]

for i, query in enumerate(queries, start=1):
    print(f"\n=== Query {i} ===")
    print(con.execute(query).df().to_string(index=False))

con.close()