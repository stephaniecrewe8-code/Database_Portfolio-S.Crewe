# Adapted for this portfolio from Michael Konsdu Ampadu's Module 03 example.
# Source: https://github.com/MichaelKonsduAmpadu/michael-sql.portfolio
"""Task 2 (continued): a composite index is only usable from its leading column."""
import sqlite3, statistics, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE / "warehouse.db"

def ensure_db():
    if not DB.exists():
        con = sqlite3.connect(DB)
        con.executescript((HERE / "setup.sql").read_text(encoding="utf-8"))
        con.commit()
        con.close()
    return DB

src = sqlite3.connect(ensure_db())
con = sqlite3.connect(":memory:")
src.backup(con)
src.close()
con.execute("CREATE INDEX idx_cust_status ON orders(customer_id, status)")

def loop_ms(q, n=200):
    t = time.perf_counter()
    for _ in range(n):
        con.execute(q).fetchall()
    return (time.perf_counter() - t) * 1000 / n

print("composite index: idx_cust_status ON orders(customer_id, status)\n")
for label, q in [("customer_id = 42 AND status = 'late'  (uses both columns)", "SELECT order_id FROM orders WHERE customer_id = 42 AND status = 'late'"),
                 ("customer_id = 42                      (leading column only)", "SELECT order_id FROM orders WHERE customer_id = 42"),
                 ("status = 'late'                        (second column only)", "SELECT order_id FROM orders WHERE status = 'late'")]:
    plan = " / ".join(r[3] for r in con.execute("EXPLAIN QUERY PLAN " + q))
    print(f"{label:62} {loop_ms(q):8.4f} ms | {plan}")
