import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

N = np.array([200, 400, 800, 1200, 1600, 2000])
cuda_time = np.array([0.300, 0.332, 1.157, 3.740, 8.540, 16.610])
omp_time = np.array([1.7, 11.9, 48.6, 146.0, 383.8, 662.0])

plt.figure(figsize=(9, 5))
plt.plot(N, omp_time, 'o-', label='OpenMP (8 потоков CPU)', color='red')
plt.plot(N, cuda_time, 'o-', label='CUDA (RTX 5050, TILE=32)', color='green')
plt.xlabel('Размер матрицы (N)')
plt.ylabel('Время, мс')
plt.title('Сравнение времени: CPU (OpenMP) vs GPU (CUDA)')
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig('cuda_vs_omp.png', dpi=150)

tiles = [8, 16, 32, 64]
tile_times = [61.495, 59.940, 16.610, 13.408]

plt.figure(figsize=(8, 5))
plt.bar([str(t) for t in tiles], tile_times, color='skyblue')
plt.xlabel('Размер плитки (TILE_SIZE)')
plt.ylabel('Время для N=2000, мс')
plt.title('Влияние размера блока на производительность CUDA')
plt.grid(True, axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('cuda_tiles.png', dpi=150)

print("Готово: cuda_vs_omp.png, cuda_tiles.png")