import subprocess, csv, re, sys
from pathlib import Path

sizes = [200, 400, 800, 1200, 1600, 2000]
procs = [1, 2, 4, 8]
exe = Path("build/windows-release/lab3.exe")

if not exe.exists():
    sys.exit("Не найден exe. Сначала собери проект!")

results = []

for N in sizes:
    for P in procs:
        times = []
        for _ in range(3):
            out = subprocess.check_output(
                ["mpiexec", "-n", str(P), str(exe), str(N)],
                text=True
            )
            m = re.search(r"Time:\s*([\d.]+)\s*ms", out)
            if not m:
                print(out); sys.exit("Не разобрал время")
            times.append(float(m.group(1)))
        
        avg = sum(times) / len(times)
        results.append((N, P, avg))
        print(f"N={N:4d}, Procs={P:2d}, time={avg:10.3f} ms")

with open("results_mpi_local.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["N", "processes", "time_ms"])
    w.writerows(results)