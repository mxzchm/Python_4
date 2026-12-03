import pandas as pd
from sqlalchemy import bindparam, create_engine, text

# нужен lab.db из task_3.py
engine = create_engine("sqlite:///lab.db")

# 9.1 Extract: только нужные столбцы и фильтр прямо в запросе
query = text("""
    SELECT id, name, department, salary, hire_date
    FROM employees
    WHERE department IN :depts AND hire_date >= :since
""").bindparams(bindparam("depts", value=["IT", "Sales", "Finance"], expanding=True),
                since="2014-01-01")
with engine.connect() as conn:
    df = pd.read_sql_query(query, conn, parse_dates=["hire_date"])
print("Extract:")
print(df)

# 9.2 Transform: категория зарплаты и стаж
df["salary_category"] = pd.cut(df["salary"], bins=[0, 80000, 120000, float("inf")],
                               labels=["low", "medium", "high"], right=False).astype(str)
df["tenure_years"] = ((pd.Timestamp.today() - df["hire_date"]).dt.days / 365.25).round(1)
df["hire_date"] = df["hire_date"].dt.strftime("%Y-%m-%d")
print("\nTransform:")
print(df)

# 9.3 Load: пишем в новую таблицу и считаем агрегацию в SQL
df.to_sql("employees_enriched", engine, if_exists="replace", index=False)

with engine.connect() as conn:
    result = pd.read_sql_query("""
        SELECT department, salary_category,
               COUNT(*) AS employees,
               ROUND(AVG(salary)) AS avg_salary,
               ROUND(AVG(tenure_years), 1) AS avg_tenure
        FROM employees_enriched
        GROUP BY department, salary_category
        ORDER BY department, salary_category
    """, conn)
print("\nLoad, итоговая агрегация:")
print(result)
