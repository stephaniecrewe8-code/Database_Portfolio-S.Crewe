# Adapted for this portfolio from Michael Konsdu Ampadu's Module 03 example.
# Source: https://github.com/MichaelKonsduAmpadu/michael-sql.portfolio
"""Pod study: demonstrates SQL logical clause order on the Module 03 dataset."""
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE / "warehouse.db"


def ensure_db():
    if not DB.exists():
        with sqlite3.connect(DB) as con:
            con.executescript((HERE / "setup.sql").read_text(encoding="utf-8"))
    return DB


def main():
    # Run on an in-memory copy and add one customer with no orders. This makes
    # the LEFT JOIN / WHERE distinction observable without changing warehouse.db.
    with sqlite3.connect(ensure_db()) as source:
        con = sqlite3.connect(":memory:")
        source.backup(con)

    con.execute(
        "INSERT INTO customer(customer_id, name, city) VALUES (9001, 'No Orders', 'Hamm')"
    )

    def attempt(label, sql):
        try:
            rows = con.execute(sql).fetchall()
            print(f"{label}: {rows if len(rows) <= 3 else str(len(rows)) + ' rows'}")
        except sqlite3.Error as exc:
            print(f"{label}: ERROR -> {exc}")

    print("== 1. WHERE filters rows before grouping; HAVING filters groups after ==")
    attempt(
        "customers with >=6 LATE orders",
        "SELECT COUNT(*) FROM (SELECT customer_id FROM orders "
        "WHERE status='late' GROUP BY customer_id HAVING COUNT(*) >= 6)",
    )
    attempt(
        "customers with >=30 orders of any status",
        "SELECT COUNT(*) FROM (SELECT customer_id FROM orders "
        "GROUP BY customer_id HAVING COUNT(*) >= 30)",
    )
    attempt(
        "customers with >=6 late orders using HAVING SUM(status='late')",
        "SELECT COUNT(*) FROM (SELECT customer_id FROM orders "
        "GROUP BY customer_id HAVING SUM(status='late') >= 6)",
    )

    print("\n== 2. Aggregate functions cannot be used in WHERE ==")
    attempt(
        "WHERE COUNT(*) > 5",
        "SELECT customer_id FROM orders WHERE COUNT(*) > 5 GROUP BY customer_id",
    )

    print("\n== 3. Window results must be filtered in an outer query ==")
    attempt(
        "WHERE rn = 1 in same SELECT",
        "SELECT customer_id, ROW_NUMBER() OVER "
        "(PARTITION BY customer_id ORDER BY order_id) AS rn "
        "FROM orders WHERE rn = 1",
    )
    attempt(
        "wrapped query, rn = 1",
        "SELECT COUNT(*) FROM (SELECT customer_id, ROW_NUMBER() OVER "
        "(PARTITION BY customer_id ORDER BY order_id) AS rn FROM orders) "
        "WHERE rn = 1",
    )

    print("\n== 4. SELECT aliases are visible in ORDER BY ==")
    attempt(
        "ORDER BY alias",
        "SELECT customer_id AS cid, COUNT(*) AS n FROM orders "
        "GROUP BY customer_id ORDER BY n DESC, cid LIMIT 2",
    )

    print("\n== 5. LIMIT is applied after ORDER BY ==")
    attempt(
        "descending, first row",
        "SELECT order_id FROM orders ORDER BY order_id DESC LIMIT 1",
    )
    attempt(
        "ascending, first row",
        "SELECT order_id FROM orders ORDER BY order_id ASC LIMIT 1",
    )

    print("\n== 6. DISTINCT removes duplicate projected rows ==")
    attempt(
        "distinct statuses",
        "SELECT DISTINCT status FROM orders ORDER BY status",
    )

    print("\n== 7. LEFT JOIN condition in ON vs WHERE ==")
    attempt(
        "condition in ON (retains all 2001 customers)",
        "SELECT COUNT(DISTINCT c.customer_id) FROM customer c "
        "LEFT JOIN orders o ON o.customer_id=c.customer_id AND o.status='late'",
    )
    attempt(
        "condition in WHERE (drops the customer with no matching order)",
        "SELECT COUNT(DISTINCT c.customer_id) FROM customer c "
        "LEFT JOIN orders o ON o.customer_id=c.customer_id WHERE o.status='late'",
    )
    con.close()


if __name__ == "__main__":
    main()
