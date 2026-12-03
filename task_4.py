import time
import tracemalloc

import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

# сначала надо запустить task_3.py (там создается lab.db)
engine = create_engine("sqlite:///lab.db")

# 4.1 параметры через bindparams
query = text("SELECT * FROM employees WHERE department = :dept AND salary > :min_salary")
query = query.bindparams(dept="IT", min_salary=100000)
with engine.connect() as conn:
    print(pd.read_sql_query(query, conn))

# для сравнения нужна большая таблица, делаю 1 млн строк
n = 1_000_000
rng = np.random.default_rng(0)
big = pd.DataFrame({
    "id": np.arange(n),
    "name": ["Employee_" + str(i) for i in range(n)],
    "department": rng.choice(["IT", "HR", "Sales", "Finance", "Support"], n),
    "salary": rng.integers(30000, 250000, n),
    "hire_date": "2020-01-01",
})
big.to_sql("employees_big", engine, if_exists="replace", index=False, chunksize=100000)
print("\nтаблица employees_big создана")

# 4.2 + 4.3 подход 1: фильтр в SQL
tracemalloc.start()
start = time.time()
q = text("SELECT * FROM employees_big WHERE department = :dept AND salary > :s")
q = q.bindparams(dept="IT", s=200000)
with engine.connect() as conn:
    df_sql = pd.read_sql_query(q, conn)
t_sql = time.time() - start
peak_sql = tracemalloc.get_traced_memory()[1] / 1024 / 1024
tracemalloc.stop()

# подход 2: грузим все и фильтруем в pandas
tracemalloc.start()
start = time.time()
with engine.connect() as conn:
    df_all = pd.read_sql_query("SELECT * FROM employees_big", conn)
df_pandas = df_all[(df_all["department"] == "IT") & (df_all["salary"] > 200000)]
t_pandas = time.time() - start
peak_pandas = tracemalloc.get_traced_memory()[1] / 1024 / 1024
tracemalloc.stop()

print("\nФильтр в SQL:    %.2f сек, пик памяти %.1f МБ, строк %d" % (t_sql, peak_sql, len(df_sql)))
print("Фильтр в pandas: %.2f сек, пик памяти %.1f МБ, строк %d" % (t_pandas, peak_pandas, len(df_pandas)))
