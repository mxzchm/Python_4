import os
import sqlite3
import time

import numpy as np
import pandas as pd

if os.path.exists("task7.db"):
    os.remove("task7.db")
con = sqlite3.connect("task7.db")

# 7.1 таблица с явной схемой
con.execute("""
    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL,
        status TEXT NOT NULL,
        amount REAL NOT NULL
    )
""")

n = 500_000
rng = np.random.default_rng(1)
orders = pd.DataFrame({
    "order_id": np.arange(n),
    "customer_id": rng.integers(1, 50000, n),
    "status": rng.choice(["new", "paid", "shipped", "cancelled"], n),
    "amount": np.round(rng.uniform(5, 5000, n), 2),
})
orders.to_sql("orders", con, if_exists="append", index=False)
print("в orders строк:", con.execute("SELECT COUNT(*) FROM orders").fetchone()[0])

ids = rng.integers(1, 50000, 100)


def run_selects():
    for cid in ids:
        con.execute("SELECT COUNT(*), SUM(amount) FROM orders WHERE customer_id = ?", (int(cid),)).fetchone()


# 7.3 select без индекса
start = time.time()
run_selects()
t_no_index = time.time() - start

# 7.2 индекс по customer_id
con.execute("CREATE INDEX idx_customer ON orders(customer_id)")
con.commit()

# select с индексом
start = time.time()
run_selects()
t_index = time.time() - start

print("\n100 запросов без индекса: %.3f сек" % t_no_index)
print("100 запросов с индексом:  %.3f сек" % t_index)

# 7.4 как pandas-типы превращаются в типы sqlite
types_df = pd.DataFrame({
    "a_int64": [1, 2],
    "b_Int64": pd.array([1, None], dtype="Int64"),
    "c_float64": [1.5, 2.5],
    "d_bool": [True, False],
    "e_object": ["a", "b"],
    "f_datetime": pd.to_datetime(["2024-01-01", "2024-06-30"]),
    "g_category": pd.Series(["x", "y"], dtype="category"),
})
types_df.to_sql("types_test", con, if_exists="replace", index=False)

print("\nТипы в sqlite:")
for row in con.execute("PRAGMA table_info(types_test)"):
    print(row[1], "->", row[2])

con.close()
