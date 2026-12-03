import os
import runpy

# запускаем все задачи по порядку (task_3 должен идти до task_4 и task_9, т.к. создает lab.db)
os.chdir(os.path.dirname(os.path.abspath(__file__)))

for i in range(1, 10):
    print("\n" + "=" * 60)
    print("Задача", i)
    print("=" * 60)
    runpy.run_path(f"task_{i}.py")
