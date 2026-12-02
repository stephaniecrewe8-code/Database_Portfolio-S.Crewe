# Adapted for this portfolio from Michael Konsdu Ampadu's Module 03 example.
# Source: https://github.com/MichaelKonsduAmpadu/michael-sql.portfolio
"""Task 5: compare aggregate, correlated-subquery, and window-function reports."""
import sqlite3
import statistics
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE / "warehouse.db"


def ensure_db():
    if not DB.exists():
        with sqlite3.connect(DB) as con:
            con.executescript((HERE / "setup.sql").read_text(encoding="utf-8"))
    return DB


def fresh_copy():
    with sqlite3.connect(ensure_db()) as source:
        target = sqlite3.connect(":memory:")
        source.backup(target)
    return target


# The original grouped report from the course.
Q_GROUP = """
SELECT c.customer_id, c.name, COUNT(*) AS late_orders
FROM orders o
JOIN customer c ON c.customer_id = o.customer_id
WHERE o.status = 'late'
GROUP BY c.customer_id, c.name
ORDER BY late_orders DESC, c.customer_id
"""

# The scalar correlated subquery counts matching orders separately for each customer.
# EXISTS preserves the original report's behavior: customers with zero late orders
# are not included.
Q_CORR = """
SELECT c.customer_id, c.name,
       (SELECT COUNT(*)
        FROM orders o
        WHERE o.customer_id = c.customer_id
          AND o.status = 'late') AS late_orders
FROM customer c
WHERE EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.customer_id = c.customer_id
      AND o.status = 'late'
)
ORDER BY late_orders DESC, c.customer_id
"""

# The window function counts late orders on each joined row; DISTINCT reduces the
# repeated per-order rows to one result row per customer.
Q_WIN = """
SELECT DISTINCT customer_id, name, late_orders
FROM (
    SELECT c.customer_id, c.name,
           COUNT(*) OVER (PARTITION BY c.customer_id) AS late_orders
    FROM orders o
    JOIN customer c ON c.customer_id = o.customer_id
    WHERE o.status = 'late'
)
ORDER BY late_orders DESC, customer_id
"""


def explain(con, query):
    return [row[3] for row in con.execute("EXPLAIN QUERY PLAN " + query)]


def measure(con, query, runs=5):
    timings = []
    result = None
    for _ in range(runs):
        start = time.perf_counter()
        result = con.execute(query).fetchall()
        timings.append((time.perf_counter() - start) * 1000)
    return statistics.median(timings), result


def independent_python_result(con):
    counts = {}
    for customer_id, in con.execute("SELECT customer_id FROM orders WHERE status='late'"):
        counts[customer_id] = counts.get(customer_id, 0) + 1
    names = dict(con.execute("SELECT customer_id, name FROM customer"))
    return sorted(
        [(customer_id, names[customer_id], count) for customer_id, count in counts.items()],
        key=lambda row: (-row[2], row[0]),
    )


def report(label, con, query):
    ms, rows = measure(con, query)
    print(f"{label:24} median of 5: {ms:9.2f} ms | rows {len(rows)}")
    for line in explain(con, query):
        print("   ", line)
    return rows


if __name__ == "__main__":
    print("========== BASELINE: NO SECONDARY INDEX ==========")
    baseline = fresh_copy()
    expected = independent_python_result(baseline)
    grouped = report("GROUP BY", baseline, Q_GROUP)
    correlated = report("Correlated subquery", baseline, Q_CORR)
    windowed = report("Window COUNT", baseline, Q_WIN)

    print("\n========== CORRECTNESS ==========")
    print("GROUP BY == correlated:", grouped == correlated)
    print("GROUP BY == window:", grouped == windowed)
    print("GROUP BY == independent Python:", grouped == expected)
    assert grouped == correlated == windowed == expected

    print("\n========== WITH INDEX (status, customer_id) ==========")
    indexed = fresh_copy()
    indexed.execute(
        "CREATE INDEX idx_orders_status_customer ON orders(status, customer_id)"
    )
    indexed_grouped = report("GROUP BY + index", indexed, Q_GROUP)
    indexed_correlated = report("Correlated + index", indexed, Q_CORR)
    indexed_windowed = report("Window + index", indexed, Q_WIN)

    print("\n========== INDEXED CORRECTNESS ==========")
    print("all three indexed results equal baseline:", indexed_grouped == indexed_correlated == indexed_windowed == grouped)
    assert indexed_grouped == indexed_correlated == indexed_windowed == grouped

    print("\nInterpretation:")
    print("- GROUP BY expresses the report directly and is usually easiest to read.")
    print("- The correlated form is concise but may repeat a lookup for each customer.")
    print("- The window form keeps row-level detail while attaching a per-customer count; DISTINCT collapses it to one row per customer.")
    print("- Compare the printed plans and timings on your machine; do not assume the index makes every form faster.")
