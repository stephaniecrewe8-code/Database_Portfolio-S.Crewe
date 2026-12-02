# Adapted for this portfolio from Michael Konsdu Ampadu's Module 03 example.
# Source: https://github.com/MichaelKonsduAmpadu/michael-sql.portfolio
"""Verify Module 03's deterministic warehouse dataset and basic invariants."""
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE / "warehouse.db"
EXPECTED = {
    "customer": 2_000,
    "product": 500,
    "orders": 60_000,
    "order_line": 240_000,
}


def main():
    if not DB.exists():
        raise SystemExit(
            "warehouse.db not found. Run: "
            "sqlite3 Module03/warehouse.db < Module03/setup.sql"
        )

    with sqlite3.connect(DB) as con:
        print("SQLite version:", sqlite3.sqlite_version)
        failed = False
        for table, expected in EXPECTED.items():
            actual = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            ok = actual == expected
            print(f"{table:12} {actual:>8,} rows (expected {expected:,}) "
                  f"{'PASS' if ok else 'FAIL'}")
            failed |= not ok

        duplicate_lines = con.execute("""
            SELECT COUNT(*) FROM (
                SELECT order_id, product_id, qty, COUNT(*) AS n
                FROM order_line
                GROUP BY order_id, product_id, qty
                HAVING COUNT(*) > 1
            )
        """).fetchone()[0]
        print("duplicate line-key groups:", duplicate_lines,
              "(intentional: repeated line tuples demonstrate bag semantics)")

        date_range = con.execute(
            "SELECT MIN(ordered_on), MAX(ordered_on) FROM orders"
        ).fetchone()
        print("order date range:", date_range[0], "to", date_range[1])

        if failed:
            raise SystemExit("Dataset verification failed; rebuild warehouse.db.")
        print("DATASET CHECK: PASS")


if __name__ == "__main__":
    main()
