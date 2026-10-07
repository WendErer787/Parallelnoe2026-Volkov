import subprocess, os, csv, sys, re
from pathlib import Path

sizes = [200, 400, 800, 1200, 1600, 2000]
threads = [1, 2, 4, 8]

exe = Path("build/windows-release/lab2.exe")
if not exe.exists():
    sys.exit("Не найден " + str(exe))

results = []

for N in sizes:
    for T in threads:
        if T > (os.cpu_count() or 1):
            continue

        times = []
        for _ in range(3):
            env = os.environ.copy()
            env["OMP_NUM_THREADS"] = str(T)

            out = subprocess.check_output(
                [str(exe), str(N), str(T)],
                env=env, text=True
            )
            m = re.search(r"Time:\s*([\d.]+)\s*ms", out)
            if not m:
                print(out)
                sys.exit("Не удалось разобрать время")
            times.append(float(m.group(1)))

        avg = sum(times) / len(times)
        results.append((N, T, avg))
        print(f"N={N:4d}, threads={T:2d}, time={avg:10.3f} ms")

with open("results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["N", "threads", "time_ms"])
    w.writerows(results)

print("Сохранено: results.csv")