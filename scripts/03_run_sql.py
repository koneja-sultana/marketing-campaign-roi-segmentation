"""Run every sql/*.sql file (in name order) against an in-memory DuckDB and save results to outputs/.

Each file may hold several statements separated by semicolons. Statements that return rows are
saved to outputs/<file stem>.csv (a numeric suffix is added if a file returns more than one result).
The customers table is loaded from data/clean/customers_clean.csv through pandas, so no
DuckDB-only file-reading syntax appears in the SQL itself. Everything in sql/ is ANSI-style
and should run on Snowflake with minor changes (date type, CREATE TABLE AS).
"""
import re
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

con = duckdb.connect(":memory:")
clean = pd.read_csv(ROOT / "data" / "clean" / "customers_clean.csv", parse_dates=["Dt_Customer"])

for f in sorted((ROOT / "sql").glob("*.sql")):
    text = f.read_text()
    no_comments = "\n".join(l for l in text.splitlines() if not l.strip().startswith("--"))
    stmts = [s.strip() for s in no_comments.split(";") if s.strip()]
    n_out = 0
    for s in stmts:
        res = con.execute(s)
        if re.match(r"(?is)^\s*(with|select)", s):
            df = res.fetchdf()
            n_out += 1
            name = f.stem + ("" if n_out == 1 else f"_{n_out}")
            df.to_csv(OUT / f"{name}.csv", index=False)
            print(f"[{f.name}] {len(df)} rows -> outputs/{name}.csv")
    if f.name.startswith("00_"):
        con.register("clean_df", clean)
        con.execute("INSERT INTO customers SELECT * FROM clean_df")
        print(f"[{f.name}] schema created, loaded {con.execute('SELECT COUNT(*) FROM customers').fetchone()[0]} customers")
