# Adapted for this portfolio from Michael Konsdu Ampadu's Module 03 example.
# Source: https://github.com/MichaelKonsduAmpadu/michael-sql.portfolio
"""Module 03 Task A: compare Module 02 query plans before and after an index."""
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "Module02" / "legacy.db"
INDEX_SQL = "CREATE INDEX ix_job_tech ON maint_job(technician)"

QUERIES = [
    ("technician = 'Beier'", "SELECT * FROM maint_job WHERE technician = 'Beier'"),
    ("machine_name = 'cnc-02'", "SELECT * FROM machine WHERE machine_name = 'cnc-02'"),
    ("technician LIKE '%ei%'", "SELECT * FROM maint_job WHERE technician LIKE '%ei%'"),
]


def show_plans(con, label):
    print(f"\n=== {label} ===")
    for title, sql in QUERIES:
        plan = con.execute("EXPLAIN QUERY PLAN " + sql).fetchall()
        print(f"\n{title}")
        for row in plan:
            print("  ", row[3])


def main():
    if not DB.exists():
        raise SystemExit(
            f"{DB} not found. Rebuild it first with: "
            "sqlite3 Module02/legacy.db < Module02/setup.sql"
        )

    print("SQLite version:", sqlite3.sqlite_version)
    # Use an in-memory copy so this experiment never changes Module02/legacy.db.
    with sqlite3.connect(DB) as source:
        con = sqlite3.connect(":memory:")
        source.backup(con)

    # Guarantee a clean baseline even if the saved legacy database was indexed earlier.
    con.execute("DROP INDEX IF EXISTS ix_job_tech")
    show_plans(con, "BASELINE — no ix_job_tech")
    con.execute(INDEX_SQL)
    show_plans(con, "AFTER CREATE INDEX ix_job_tech ON maint_job(technician)")
    print("\nInterpretation:")
    print("- Equality on technician can use ix_job_tech.")
    print("- machine_name has no index, so its query still scans machine.")
    print("- A leading-wildcard LIKE ('%ei%') cannot seek into an ordinary B-tree index.")
    print("\nThe exact plan text is SQLite-version-dependent; retain the output from this run.")
    con.close()


if __name__ == "__main__":
    main()
