# Запуск всех проверок подряд: python3 tests/run_all.py (из папки игры).
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = ["test_content.py", "test_maps.py", "test_act1.py", "test_act2.py", "test_act3.py",
         "test_flow.py", "test_help.py", "test_polish.py"]

failed = []
for name in TESTS:
    start = time.time()
    run = subprocess.run([sys.executable, os.path.join(HERE, name)], capture_output=True, text=True)
    last = [line for line in run.stdout.strip().split("\n") if line][-1:] or ["(нет вывода)"]
    bad = run.returncode != 0 or "FAIL" in run.stdout or "Traceback" in run.stderr
    print(f"{'ОШИБКА' if bad else 'ок':7} {name:18} {time.time() - start:5.1f} с   {last[0]}")
    if bad:
        failed.append(name)
        print(run.stdout[-2000:], run.stderr[-2000:])
print("\nВсе проверки пройдены." if not failed else f"\nНе прошли: {', '.join(failed)}")
sys.exit(1 if failed else 0)
