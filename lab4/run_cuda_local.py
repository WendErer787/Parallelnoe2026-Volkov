import subprocess, re, csv, sys
from pathlib import Path

sizes = [200, 400, 800, 1200, 1600, 2000]
exe = Path("build/windows-cuda-release/Release/lab4.exe")

if not exe.exists():
    sys.exit("Не найден exe. Собери проект!")

results = []

for N in sizes:
    times = []
    for _ in range(3):
        out = subprocess.check_output([str(exe), str(N)], text=True)
        m = re.search(r"Time:\s*([\d.]+)\s*ms", out)
        if not m:
            print(out); sys.exit("Не разобрал время")
        times.append(float(m.group(1)))
    
    avg = sum(times) / len(times)
    results.append((N, 32, avg))
    print(f"N={N:4d}, TILE=32, time={avg:8.3f} ms")

with open("results_cuda_size.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["N", "tile_size", "time_ms"])
    w.writerows(results)
print("Сохранено: results_cuda_size.csv")