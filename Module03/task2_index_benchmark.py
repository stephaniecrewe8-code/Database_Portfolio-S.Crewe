# Adapted for this portfolio from Michael Konsdu Ampadu's Module 03 example.
# Source: https://github.com/MichaelKonsduAmpadu/michael-sql.portfolio
"""Task 2: compare query plans and timings with one secondary index at a time."""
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


# Q_DASH is the exact 2025 city dashboard from Task 1.
QUERIES = {
    "Q_DASH  2025 city revenue dashboard": """SELECT c.city,
        COUNT(DISTINCT c.customer_id) AS customers,
        ROUND(SUM(ol.qty * p.price), 2) AS revenue
        FROM customer c
        JOIN orders o ON o.customer_id = c.customer_id
        JOIN order_line ol ON ol.order_id = o.order_id
        JOIN product p ON p.product_id = ol.product_id
        WHERE o.ordered_on >= '2025-01-01' AND o.ordered_on < '2026-01-01'
        GROUP BY c.city ORDER BY revenue DESC""",
    "Q_ONE  revenue of customer 42": """SELECT ROUND(SUM(ol.qty * p.price), 2)
        FROM orders o
        JOIN order_line ol ON ol.order_id = o.order_id
        JOIN product p ON p.product_id = ol.product_id
        WHERE o.customer_id = 42""",
    "Q_CUST orders of customer 42": "SELECT order_id, status FROM orders WHERE customer_id = 42",
    "Q_MONTH orders in March 2025": """SELECT COUNT(*) FROM orders
        WHERE ordered_on >= '2025-03-01' AND ordered_on < '2025-04-01'""",
    "Q_DAY single-day lookup": """SELECT o.order_id, o.ordered_on, c.name
        FROM orders o JOIN customer c ON c.customer_id = o.customer_id
        WHERE o.ordered_on = '2026-02-14'""",
    "Q_STAT shipped orders (60%)": "SELECT * FROM orders WHERE status = 'shipped'",
}

INDEXES = {
    "idx_orders_customer  orders(customer_id)": "CREATE INDEX idx_orders_customer ON orders(customer_id)",
    "ix_orders_ordered_on orders(ordered_on)": "CREATE INDEX ix_orders_ordered_on ON orders(ordered_on)",
    "ix_orderline_order   order_line(order_id)": "CREATE INDEX ix_orderline_order ON order_line(order_id)",
    "ix_orderline_product order_line(product_id)": "CREATE INDEX ix_orderline_product ON order_line(product_id)",
    "idx_ol_cover         order_line(order_id,product_id,qty)": "CREATE INDEX idx_ol_cover ON order_line(order_id, product_id, qty)",
    "idx_orders_status    orders(status)": "CREATE INDEX idx_orders_status ON orders(status)",
}


def plan(con, query):
    return [row[3] for row in con.execute("EXPLAIN QUERY PLAN " + query)]


def median_ms(con, query, runs=5):
    timings = []
    for _ in range(runs):
        start = time.perf_counter()
        con.execute(query).fetchall()
        timings.append((time.perf_counter() - start) * 1000)
    return statistics.median(timings)


def loop_ms(con, query, runs=300):
    start = time.perf_counter()
    for _ in range(runs):
        con.execute(query).fetchall()
    return (time.perf_counter() - start) * 1000 / runs


if __name__ == "__main__":
    print("========== 1. EACH INDEX ADDED ALONE TO A CLEAN BASELINE ==========")
    base = fresh_copy()
    baseline = {
        name: (median_ms(base, query), plan(base, query))
        for name, query in QUERIES.items()
    }
    print("BASELINE (no secondary index), median of 5 runs:")
    for name, (ms, query_plan) in baseline.items():
        print(f"  {name:38} {ms:9.2f} ms | {' / '.join(query_plan)}")

    print("\nindex | query | baseline ms | with index ms | speed-up | plan changed? | plan with index")
    for index_name, ddl in INDEXES.items():
        con = fresh_copy()
        con.execute(ddl)
        for query_name, query in QUERIES.items():
            ms = median_ms(con, query)
            query_plan = plan(con, query)
            baseline_ms, baseline_plan = baseline[query_name]
            speedup = baseline_ms / ms if ms else float("inf")
            changed = "YES" if query_plan != baseline_plan else "no"
            print(
                f"{index_name.split()[0]:22} | {query_name[:6]} | "
                f"{baseline_ms:9.2f} | {ms:9.2f} | {speedup:6.1f}x | "
                f"{changed:3} | {' / '.join(query_plan)}"
            )
        con.close()

    print("\n========== 2. CUMULATIVE BUILD-UP FOR Q_ONE ==========")
    con = fresh_copy()
    query = QUERIES["Q_ONE  revenue of customer 42"]
    print(f"{'step':52} {'median ms':>10}  plan")
    print(f"{'0 baseline':52} {median_ms(con, query):10.2f}  {' / '.join(plan(con, query))}")
    for label, key in [
        ("1 + idx_orders_customer", "idx_orders_customer  orders(customer_id)"),
        ("2 + ix_orderline_order", "ix_orderline_order   order_line(order_id)"),
    ]:
        con.execute(INDEXES[key])
        print(f"{label:52} {median_ms(con, query):10.2f}  {' / '.join(plan(con, query))}")
    con.close()

    print("\n========== 3. COVERING vs NON-COVERING ==========")
    covering_query = "SELECT SUM(qty) FROM order_line WHERE order_id = 1234"
    variants = [
        ("no index on order_line", []),
        ("ix_orderline_order (non-covering)", [INDEXES["ix_orderline_order   order_line(order_id)"]]),
        ("covering index", [INDEXES["idx_ol_cover         order_line(order_id,product_id,qty)"]]),
    ]
    for label, ddls in variants:
        con = fresh_copy()
        for ddl in ddls:
            con.execute(ddl)
        print(f"{label:38} {loop_ms(con, covering_query):9.4f} ms/query | {' / '.join(plan(con, covering_query))}")
        con.close()

    print("\n========== 4. WHEN AN INDEX CANNOT BE USED ==========")
    con = fresh_copy()
    con.execute(INDEXES["ix_orders_ordered_on orders(ordered_on)"])
    cases = [
        ("range on bare column", "SELECT COUNT(*) FROM orders WHERE ordered_on >= '2025-03-01' AND ordered_on < '2025-04-01'"),
        ("substr(ordered_on,1,7)", "SELECT COUNT(*) FROM orders WHERE substr(ordered_on,1,7) = '2025-03'"),
        ("strftime('%Y-%m', ordered_on)", "SELECT COUNT(*) FROM orders WHERE strftime('%Y-%m', ordered_on) = '2025-03'"),
        ("date(ordered_on) equality", "SELECT COUNT(*) FROM orders WHERE date(ordered_on) = '2025-03-01'"),
        ("ordered_on LIKE '2025-03%'", "SELECT COUNT(*) FROM orders WHERE ordered_on LIKE '2025-03%'"),
    ]
    for label, query in cases:
        print(
            f"{label:36} {loop_ms(con, query, 100):8.3f} ms | "
            f"result {con.execute(query).fetchone()[0]} | {' / '.join(plan(con, query))}"
        )
    con.close()

    print("\n========== 5. LOW-SELECTIVITY INDEX ==========")
    con = fresh_copy()
    con.execute(INDEXES["idx_orders_status    orders(status)"])
    status_queries = [
        ("planner's choice, status='shipped' (60%)", "SELECT * FROM orders WHERE status = 'shipped'"),
        ("forced NOT INDEXED, status='shipped'", "SELECT * FROM orders NOT INDEXED WHERE status = 'shipped'"),
        ("planner's choice, status='late' (20%)", "SELECT * FROM orders WHERE status = 'late'"),
        ("forced NOT INDEXED, status='late'", "SELECT * FROM orders NOT INDEXED WHERE status = 'late'"),
    ]
    for label, query in status_queries:
        print(f"{label:46} {median_ms(con, query):8.2f} ms | {' / '.join(plan(con, query))}")
    con.execute("ANALYZE")
    print("after ANALYZE:")
    for label, query in [
        ("status='shipped'", "SELECT * FROM orders WHERE status = 'shipped'"),
        ("status='late'", "SELECT * FROM orders WHERE status = 'late'"),
    ]:
        print(f"  {label:22} {' / '.join(plan(con, query))}")
    con.close()
