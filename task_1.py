import os
import sqlite3
from datetime import date, datetime

# 1.1 создаем базу и таблицы из SQL.txt
if os.path.exists("test.db"):
    os.remove("test.db")

con = sqlite3.connect("test.db")
cur = con.cursor()
with open("SQL.txt", encoding="utf-8") as f:
    cur.executescript(f.read())
con.commit()

# 1.2 версия БД
cur.execute("SELECT sqlite_version()")
print("Версия БД:", cur.fetchone()[0])

# 1.3 опыт работы = сколько полных лет прошло с Joining_Date
# (в данных есть дата 2021-2-10 без нуля, sqlite-функции дат с ней не работают,
# поэтому считаю в питоне)
today = date.today()
cur.execute("SELECT Teacher_Id, Joining_Date FROM Teacher")
for teacher_id, joining_date in cur.fetchall():
    d = datetime.strptime(joining_date, "%Y-%m-%d").date()
    years = today.year - d.year - ((today.month, today.day) < (d.month, d.day))
    cur.execute("UPDATE Teacher SET Experience = ? WHERE Teacher_Id = ?", (years, teacher_id))
con.commit()

# 1.4А
print("\n--- 1.4А ---")
cur.execute("SELECT * FROM School")
for school_id, name, places in cur.fetchall():
    print("Данные по школе")
    print("• ID школы:", school_id)
    print("• Название школы:", name)
    print("• Количество мест:", places)
    print()

cur.execute("SELECT * FROM Teacher")
for t_id, name, school_id, joining, speciality, salary, exp in cur.fetchall():
    print("Данные по учителю")
    print("• ID Учителя:", t_id)
    print("• Имя учителя:", name)
    print("• ID школы:", school_id)
    print("• Дата начала работы:", joining)
    print("• Специализация:", speciality)
    print("• Зарплата:", salary)
    print("• Опыт работы:", exp)
    print()

# 1.4Б - учителя + название школы
print("--- 1.4Б ---")
cur.execute("""
    SELECT t.Teacher_Id, t.Teacher_Name, t.School_Id, s.School_Name,
           t.Joining_Date, t.Speciality, t.Salary, t.Experience
    FROM Teacher t
    JOIN School s ON s.School_Id = t.School_Id
""")
for t_id, name, school_id, school_name, joining, speciality, salary, exp in cur.fetchall():
    print("• ID Учителя:", t_id)
    print("• Имя учителя:", name)
    print("• ID школы:", school_id)
    print("• Название школы:", school_name)
    print("• Дата начала работы:", joining)
    print("• Специализация:", speciality)
    print("• Зарплата:", salary)
    print("• Опыт работы:", exp)
    print()

con.close()
