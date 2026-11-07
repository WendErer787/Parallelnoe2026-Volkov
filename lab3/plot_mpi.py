import pandas as pd
import matplotlib.pyplot as plt

# Читаем данные с кластера
df = pd.read_csv("results_mpi_cluster.csv")

# 1. График времени
plt.figure(figsize=(9, 5))
for N in sorted(df.N.unique()):
    sub = df[df.N == N].sort_values("processes")
    plt.plot(sub.processes, sub.time_ms, "o-", label=f"N={N}")
plt.xlabel("Число процессов")
plt.ylabel("Время, мс")
plt.xscale("log", base=2)
plt.yscale("log", base=10)
plt.xticks([1, 2, 4, 8], ["1", "2", "4", "8"])
plt.grid(True, which="both", alpha=0.3)
plt.legend()
plt.title("Время умножения vs число процессов (MPI, кластер)")
plt.tight_layout()
plt.savefig("mpi_time_cluster.png", dpi=150)

# 2. График ускорения
plt.figure(figsize=(9, 5))
for N in sorted(df.N.unique()):
    sub = df[df.N == N].sort_values("processes")
    t1 = sub[sub.processes == 1].time_ms.values[0]
    speedup = t1 / sub.time_ms
    plt.plot(sub.processes, speedup, "o-", label=f"N={N}")

plt.plot([1, 2, 4, 8], [1, 2, 4, 8], "k--", alpha=0.5, label="Идеал")
plt.xlabel("Число процессов")
plt.ylabel("Ускорение S = T1 / Tp")
plt.xscale("log", base=2)
plt.xticks([1, 2, 4, 8], ["1", "2", "4", "8"])
plt.grid(True, alpha=0.3)
plt.legend()
plt.title("Ускорение vs число процессов (MPI, кластер)")
plt.tight_layout()
plt.savefig("mpi_speedup_cluster.png", dpi=150)

print("Готово: mpi_time_cluster.png, mpi_speedup_cluster.png")