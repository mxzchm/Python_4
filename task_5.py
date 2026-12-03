import os
import sqlite3
import time
import tracemalloc

import numpy as np
import pandas as pd
from sqlalchemy import create_engine

# 5.1 таблица events на 2 млн строк
if os.path.exists("events.db"):
    os.remove("events.db")

con = sqlite3.connect("events.db")
con.execute("""CREATE TABLE events (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    event_type TEXT,
    amount REAL)""")

rng = np.random.default_rng(1)
types = ["click", "view", "purchase", "login", "logout"]
for i in range(10):  # 10 раз по 200 000
    part = pd.DataFrame({
        "id": np.arange(i * 200000, (i + 1) * 200000),
        "user_id": rng.integers(1, 10000, 200000),
        "event_type": rng.choice(types, 200000),
        "amount": np.round(rng.uniform(0, 1000, 200000), 2),
    })
    part.to_sql("events", con, if_exists="append", index=False)
con.commit()
con.close()
print("events создана")

engine = create_engine("sqlite:///events.db")

# 5.2 читаем целиком
tracemalloc.start()
start = time.time()
with engine.connect() as conn:
    df = pd.read_sql("SELECT * FROM events", conn)
res_full = df.groupby("event_type")["amount"].agg(["count", "sum", "mean"])
t_full = time.time() - start
peak_full = tracemalloc.get_traced_memory()[1] / 1024 / 1024
tracemalloc.stop()
del df

# 5.3 читаем по 100 000 строк и считаем агрегацию по частям
tracemalloc.start()
start = time.time()
parts = []
with engine.connect() as conn:
    for chunk in pd.read_sql("SELECT * FROM events", conn, chunksize=100_000):
        parts.append(chunk.groupby("event_type")["amount"].agg(["count", "sum"]))
res_chunk = pd.concat(parts).groupby(level=0).sum()
res_chunk["mean"] = res_chunk["sum"] / res_chunk["count"]
t_chunk = time.time() - start
peak_chunk = tracemalloc.get_traced_memory()[1] / 1024 / 1024
tracemalloc.stop()

# 5.4 агрегация сразу в SQL
start = time.time()
with engine.connect() as conn:
    res_sql = pd.read_sql("""
        SELECT event_type, COUNT(*) AS count, SUM(amount) AS sum, AVG(amount) AS mean
        FROM events GROUP BY event_type ORDER BY event_type
    """, conn, index_col="event_type")
t_sql = time.time() - start

print("\nread_sql целиком: %.2f сек, пик %.1f МБ" % (t_full, peak_full))
print("chunksize:        %.2f сек, пик %.1f МБ" % (t_chunk, peak_chunk))
print("SQL GROUP BY:     %.2f сек" % t_sql)

print("\nРезультат SQL:")
print(res_sql)
print("\nсовпадает с read_sql целиком:", np.allclose(res_full.sort_index(), res_sql.sort_index()))
print("совпадает с chunksize:       ", np.allclose(res_chunk.sort_index(), res_sql.sort_index()))
