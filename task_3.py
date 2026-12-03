import os

import pandas as pd
from sqlalchemy import create_engine

# 3.1 файл lab.db
if os.path.exists("lab.db"):
    os.remove("lab.db")
engine = create_engine("sqlite:///lab.db")

# 3.2 датафрейм employees
employees = pd.DataFrame({
    "id": range(1, 13),
    "name": ["Алексей", "Мария", "Дмитрий", "Ольга", "Сергей", "Анна",
             "Игорь", "Елена", "Павел", "Наталья", "Виктор", "Юлия"],
    "department": ["IT", "HR", "IT", "Sales", "Finance", "IT",
                   "Sales", "HR", "Finance", "IT", "Sales", "Finance"],
    "salary": [150000, 60000, 120000, 80000, 95000, 200000,
               70000, 55000, 110000, 45000, 130000, 85000],
    "hire_date": ["2015-03-12", "2018-07-23", "2020-01-15", "2019-11-02",
                  "2016-05-30", "2012-09-01", "2021-02-10", "2022-06-18",
                  "2017-12-05", "2023-04-03", "2014-08-25", "2019-03-19"],
})

# 3.3 записываем в БД
employees.to_sql("employees", engine, if_exists="replace", index=False)

# 3.4 читаем двумя способами
df_table = pd.read_sql_table("employees", engine)
print("read_sql_table:")
print(df_table)

df_query = pd.read_sql_query("SELECT * FROM employees WHERE salary > 100000", engine)
print("\nread_sql_query:")
print(df_query)
