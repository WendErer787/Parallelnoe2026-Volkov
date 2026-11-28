import numpy as np
import sys

N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000

def load(p):
    with open(p) as f:
        f.readline()
        return np.loadtxt(f, dtype=np.int64)

A = load(f"data/A{N}.txt")
B = load(f"data/B{N}.txt")
C = load(f"data/C{N}.txt")

diff = np.abs(C - A @ B).max()
print(f"Размер: {N}x{N}")
print(f"Макс. разница: {diff}")
print("OK" if diff == 0 else "ОШИБКА")