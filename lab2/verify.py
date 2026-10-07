import numpy as np
import sys
sys.path.insert(0, ".")
import subprocess, os

def load(p):
    with open(p) as f:
        f.readline()
        return np.loadtxt(f, dtype=np.int64)

for N in [200, 400, 800, 1200, 1600, 2000]:
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "8"
    subprocess.run([r"build\windows-release\lab2.exe", str(N), "8"],
                   env=env, check=True, capture_output=True)

    A = load(f"data/A{N}.txt")
    B = load(f"data/B{N}.txt")
    C = load(f"data/C{N}.txt")
    diff = np.abs(C - A @ B).max()
    print(f"N={N:4d}  max|C - A*B| = {diff}  {'OK' if diff == 0 else 'ОШИБКА'}")