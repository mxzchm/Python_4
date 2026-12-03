import os
import sqlite3
import time

import numpy as np
import pandas as pd

n = 200_000
rng = np.random.default_rng(42)
df = pd.DataFrame({
    "id": np.arange(n),
    "user_id": rng.integers(1, 10000, n),
    "event_type": rng.choice(["click", "view", "purchase", "login", "logout"], n),
    "amount": np.round(rng.uniform(0, 1000, n), 2),
})


def new_db(name):
    if os.path.exists(name):
        os.remove(name)
    return sqlite3.connect(name)


# 6.1 способ 1: по умолчанию
con = new_db("t6_default.db")
start = time.time()
df.to_sql("events", con, index=False)
t_default = time.time() - start
con.close()

# способ 2: method='multi' + chunksize (4 колонки * 5000 = 20000 параметров, в лимит sqlite влезает)
con = new_db("t6_multi.db")
start = time.time()
df.to_sql("events", con, index=False, method="multi", chunksize=5000)
t_multi = time.time() - start
con.close()

# способ 3: executemany через sqlite3
con = new_db("t6_native.db")
start = time.time()
con.execute("CREATE TABLE events (id INTEGER, user_id INTEGER, event_type TEXT, amount REAL)")
con.executemany("INSERT INTO events VALUES (?, ?, ?, ?)", df.itertuples(index=False, name=None))
con.commit()
t_native = time.time() - start
con.close()

# для сравнения: вставка по одной строке с commit (только 3000 строк, иначе очень долго)
con = new_db("t6_slow.db")
con.execute("CREATE TABLE events (id INTEGER, user_id INTEGER, event_type TEXT, amount REAL)")
start = time.time()
for row in df.head(3000).itertuples(index=False, name=None):
    con.execute("INSERT INTO events VALUES (?, ?, ?, ?)", row)
    con.commit()
t_slow = time.time() - start
con.close()

# 6.2
print("Запись 200 000 строк:")
print("to_sql по умолчанию:   %.2f сек" % t_default)
print("to_sql multi:          %.2f сек" % t_multi)
print("sqlite3 executemany:   %.2f сек" % t_native)
print("по одной строке + commit: 3000 строк за %.2f сек (на 200 000 было бы ~%.0f сек)"
      % (t_slow, t_slow / 3000 * n))

# 6.3 append и replace
con = new_db("t6_modes.db")
df.to_sql("events", con, index=False)

start = time.time()
df.to_sql("events", con, if_exists="append", index=False)
t_append = time.time() - start

start = time.time()
df.to_sql("events", con, if_exists="replace", index=False)
t_replace = time.time() - start
con.close()

print("\nif_exists='append':  %.2f сек" % t_append)
print("if_exists='replace': %.2f сек" % t_replace)

# в pandas to_sql по умолчанию уже использует executemany, поэтому на sqlite
# разница между первыми тремя способами небольшая, а вот commit на каждую строку - очень медленно
