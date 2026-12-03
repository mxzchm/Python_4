import os
import sqlite3
import time

import duckdb
import numpy as np
import pandas as pd

# те же 200 000 строк, что в задаче 6 (тот же seed)
n = 200_000
rng = np.random.default_rng(42)
df = pd.DataFrame({
    "id": np.arange(n),
    "user_id": rng.integers(1, 10000, n),
    "event_type": rng.choice(["click", "view", "purchase", "login", "logout"], n),
    "amount": np.round(rng.uniform(0, 1000, n), 2),
})

# 8.2 сохраняем в parquet
df.to_parquet("events.parquet", index=False)

# 8.1 подключение к duckdb
con = duckdb.connect()

# 8.2 + 8.3 sql прямо по parquet, результат в датафрейм
start = time.time()
res_duck = con.execute("""
    SELECT event_type, COUNT(*) AS cnt, SUM(amount) AS total, AVG(amount) AS avg_amount
    FROM read_parquet('events.parquet')
    GROUP BY event_type
    ORDER BY event_type
""").df()
t_duck = time.time() - start
print("DuckDB по parquet:")
print(res_duck)

# duckdb умеет работать и с датафреймом напрямую
print("\nDuckDB по датафрейму df:")
print(con.execute("SELECT event_type, COUNT(*) AS cnt FROM df GROUP BY event_type ORDER BY event_type").df())

# 8.4 цепочка pandas -> SQLite -> pandas
if os.path.exists("t8.db"):
    os.remove("t8.db")
sq = sqlite3.connect("t8.db")
start = time.time()
df.to_sql("events", sq, index=False)
res_sqlite = pd.read_sql("""
    SELECT event_type, COUNT(*) AS cnt, SUM(amount) AS total, AVG(amount) AS avg_amount
    FROM events GROUP BY event_type ORDER BY event_type
""", sq)
t_sqlite = time.time() - start
sq.close()

print("\nDuckDB (parquet -> DataFrame): %.3f сек" % t_duck)
print("pandas -> SQLite -> pandas:    %.3f сек" % t_sqlite)
print("результаты совпадают:", np.allclose(res_duck.iloc[:, 1:], res_sqlite.iloc[:, 1:]))
