import shutil
import sqlite3

import pandas as pd

# 2.1-2.2 работаю с копией, чтобы при повторном запуске не ломался PRIMARY KEY
shutil.copy("Students.db", "Students_work.db")
con = sqlite3.connect("Students_work.db")

# 2.3 таблица Students в датафрейм
students = pd.read_sql("SELECT * FROM Students", con)
print(students)

# 2.4 добавляем 3 новых студентов
new_students = pd.DataFrame({
    "Student_id": [205, 206, 207],
    "Student_name": ["Дмитрий", "Екатерина", "Сергей"],
    "School_id": [1, 2, 3],
})
new_students.to_sql("Students", con, if_exists="append", index=False)
print(pd.read_sql("SELECT * FROM Students", con))

# 2.5 таблица Cars
cars = pd.DataFrame({
    "Car": ["Toyota Camry", "Lada Vesta", "Kia Rio"],
    "Student_Id": [205, 206, 207],
})
cars.to_sql("Cars", con, if_exists="replace", index=False)

# 2.6 Student_Name + Car, в консоль и в xlsx
result = pd.read_sql("""
    SELECT s.Student_name AS Student_Name, c.Car
    FROM Cars c
    JOIN Students s ON s.Student_id = c.Student_Id
""", con)
print(result)
result.to_excel("task2.xlsx", index=False)

con.commit()
con.close()
