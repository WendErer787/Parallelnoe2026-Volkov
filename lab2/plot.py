import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("results.csv")

#время-потоки
plt.figure(figsize=(9, 5))
for N in sorted(df.N.unique()):
    sub = df[df.N == N].sort_values("threads")
    plt.plot(sub.threads, sub.time_ms, "o-", label=f"N={N}")
plt.xlabel("Число потоков")
plt.ylabel("Время, мс")
plt.xscale("log", base=2)
plt.yscale("log", base=10)
plt.xticks([1, 2, 4, 8], ["1", "2", "4", "8"])
plt.grid(True, which="both", alpha=0.3)
plt.legend()
plt.title("Время умножения vs число потоков")
plt.tight_layout()
plt.savefig("omp_time.png", dpi=150)

#ускорение-потоки
plt.figure(figsize=(9, 5))
for N in sorted(df.N.unique()):
    sub = df[df.N == N].sort_values("threads")
    t1 = sub[sub.threads == 1].time_ms.values[0]
    speedup = t1 / sub.time_ms
    plt.plot(sub.threads, speedup, "o-", label=f"N={N}")
plt.plot([1, 2, 4, 8], [1, 2, 4, 8], "k--", alpha=0.5, label="Идеал")
plt.xlabel("Число потоков")
plt.ylabel("Ускорение S = T1 / Tp")
plt.xscale("log", base=2)
plt.xticks([1, 2, 4, 8], ["1", "2", "4", "8"])
plt.grid(True, alpha=0.3)
plt.legend()
plt.title("Ускорение vs число потоков")
plt.tight_layout()
plt.savefig("omp_speedup.png", dpi=150)

#эффуктивность
plt.figure(figsize=(9, 5))
for N in sorted(df.N.unique()):
    sub = df[df.N == N].sort_values("threads")
    t1 = sub[sub.threads == 1].time_ms.values[0]
    eff = t1 / (sub.time_ms * sub.threads) * 100
    plt.plot(sub.threads, eff, "o-", label=f"N={N}")
plt.axhline(100, color="k", linestyle="--", alpha=0.5, label="Идеал (100%)")
plt.xlabel("Число потоков")
plt.ylabel("Эффективность, %")
plt.xscale("log", base=2)
plt.xticks([1, 2, 4, 8], ["1", "2", "4", "8"])
plt.grid(True, alpha=0.3)
plt.legend()
plt.title("Эффективность параллелизации E = S / p")
plt.tight_layout()
plt.savefig("omp_efficiency.png", dpi=150)

print("Готово: omp_time.png, omp_speedup.png, omp_efficiency.png")