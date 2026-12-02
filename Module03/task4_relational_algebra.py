# Adapted for this portfolio from Michael Konsdu Ampadu's Module 03 example.
# Source: https://github.com/MichaelKonsduAmpadu/michael-sql.portfolio
"""Task 4: relational algebra executed literally on sets, compared with the SQL."""
import sqlite3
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

con = sqlite3.connect(ensure_db())

# relations as sets of tuples
customer = set(con.execute("SELECT customer_id, name, city FROM customer"))
orders = set(con.execute("SELECT order_id, customer_id, ordered_on, status FROM orders"))
order_line_plain = set(con.execute("SELECT order_id, product_id, qty FROM order_line"))
order_line = set(con.execute("SELECT rowid, order_id, product_id, qty FROM order_line"))   # rowid = implicit line identity
product = set(con.execute("SELECT product_id, sku, price FROM product"))

# operators
def select(rel, pred):
    return {t for t in rel if pred(t)}

def project(rel, idx):
    return {tuple(t[i] for i in idx) for t in rel}

def join(r, s, ri, si):
    index = {}
    for t in s:
        index.setdefault(t[si], []).append(t)
    return {a + b for a in r for b in index.get(a[ri], [])}

print("################ EXPRESSION 1 ################")
print("pi_name( sigma_city='Gütersloh'(customer)  JOIN_customer_id  sigma_status='late'(orders) )")
c_g = select(customer, lambda t: t[2] == "Gütersloh")
o_late = select(orders, lambda t: t[3] == "late")
joined = join(c_g, o_late, 0, 1)
alg = {t[0] for t in project(joined, [1])}
sql = {r[0] for r in con.execute("""SELECT DISTINCT c.name FROM customer c
    JOIN orders o ON o.customer_id = c.customer_id
    WHERE c.city = 'Gütersloh' AND o.status = 'late'""")}
print("algebra rows:", len(alg), "| SQL rows:", len(sql), "| IDENTICAL:", alg == sql)
no_distinct = con.execute("""SELECT c.name FROM customer c JOIN orders o ON o.customer_id = c.customer_id
    WHERE c.city = 'Gütersloh' AND o.status = 'late'""").fetchall()
print("SQL without DISTINCT (a bag):", len(no_distinct), "rows;", len(set(no_distinct)), "distinct")
print("join result before projection:", len(joined), "tuples")

print("\n################ EXPRESSION 2 (with grouping) ################")
print("gamma_city; SUM(qty*price)( customer JOIN orders JOIN order_line JOIN product )")
j1 = join(customer, orders, 0, 1)                 # customer(0-2) + orders(3-6)
j2 = join(j1, order_line, 3, 1)                   # + order_line(7-10): line_id, order_id, product_id, qty
j3 = join(j2, product, 9, 0)                      # + product(11-13): product_id, sku, price
CITY, QTY, PRICE = 2, 10, 13
agg = {}
for t in j3:
    agg[t[CITY]] = agg.get(t[CITY], 0) + t[QTY] * t[PRICE]
alg2 = sorted(((c, round(v, 2)) for c, v in agg.items()), key=lambda kv: -kv[1])
sql2 = con.execute("""SELECT c.city, ROUND(SUM(ol.qty * p.price), 2) AS revenue FROM customer c
    JOIN orders o ON o.customer_id = c.customer_id JOIN order_line ol ON ol.order_id = o.order_id
    JOIN product p ON p.product_id = ol.product_id GROUP BY c.city ORDER BY revenue DESC""").fetchall()
print("algebra :", alg2)
print("SQL     :", sql2)
print("IDENTICAL:", alg2 == sql2)
print("\n################ WHY THE LINE IDENTITY MATTERS ################")
n_rows = con.execute("SELECT COUNT(*) FROM order_line").fetchone()[0]
print("order_line rows:", n_rows, "| distinct (order_id, product_id, qty) tuples:", len(order_line_plain))
print("copies of each distinct tuple:", n_rows // len(order_line_plain))
print("order_line has no primary key, so identical lines are separate rows (a bag); a set of the three columns would collapse them.")
agg_plain = {}
cust_city = {c[0]: c[2] for c in customer}
order_cust = {o[0]: o[1] for o in orders}
price = {p[0]: p[2] for p in product}
for oid, pid, qty in order_line_plain:
    city = cust_city[order_cust[oid]]
    agg_plain[city] = agg_plain.get(city, 0) + qty * price[pid]
print("revenue if the three-column lines are treated as a set:", sorted(((c, round(v, 2)) for c, v in agg_plain.items()), key=lambda kv: -kv[1]))
print("that is exactly", n_rows // len(order_line_plain), "times smaller than the SQL result:",
      all(abs(agg_plain[c] * (n_rows // len(order_line_plain)) - dict(sql2)[c]) < 0.01 for c in agg_plain))
