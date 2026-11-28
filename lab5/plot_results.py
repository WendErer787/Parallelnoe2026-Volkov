import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
INPUT_FILE = ROOT / "results_mandelbrot.csv"


def load_results():
    if not INPUT_FILE.is_file():
        raise FileNotFoundError(
            "Файл results_mandelbrot.csv не найден. "
            "Сначала запустите python run_experiments.py."
        )

    grouped = defaultdict(list)

    with INPUT_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        required_columns = {"resolution", "threads", "time_ms"}
        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError("В CSV отсутствуют необходимые столбцы.")

        for row in reader:
            resolution = row["resolution"]
            threads = int(row["threads"])
            time_ms = float(row["time_ms"])
            if threads <= 0 or time_ms <= 0:
                raise ValueError("Число потоков и время должны быть положительными.")
            grouped[resolution].append((threads, time_ms))

    if not grouped:
        raise ValueError("В CSV нет результатов экспериментов.")

    for resolution, values in grouped.items():
        if not any(threads == 1 for threads, _ in values):
            raise ValueError(f"Для разрешения {resolution} нет замера с одним потоком.")
        values.sort(key=lambda item: item[0])

    return grouped


def main():
    results = load_results()

    plt.figure(figsize=(9, 5))
    for resolution, values in sorted(results.items()):
        threads = [item[0] for item in values]
        times = [item[1] for item in values]
        plt.plot(threads, times, "o-", label=resolution)

    plt.xlabel("Число потоков")
    plt.ylabel("Время, мс")
    plt.title("Время генерации фрактала Мандельброта")
    plt.xscale("log", base=2)
    plt.xticks([1, 2, 4, 8, 16], labels=["1", "2", "4", "8", "16"])
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(ROOT / "mandelbrot_time.png", dpi=150)
    plt.close()

    plt.figure(figsize=(9, 5))
    for resolution, values in sorted(results.items()):
        baseline = next(time_ms for threads, time_ms in values if threads == 1)
        threads = [item[0] for item in values]
        speedup = [baseline / item[1] for item in values]
        plt.plot(threads, speedup, "o-", label=resolution)

    plt.plot([1, 16], [1, 16], "k--", alpha=0.5, label="Идеальное ускорение")
    plt.xlabel("Число потоков")
    plt.ylabel("Ускорение")
    plt.title("Ускорение генерации фрактала Мандельброта")
    plt.xscale("log", base=2)
    plt.xticks([1, 2, 4, 8, 16], labels=["1", "2", "4", "8", "16"])
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(ROOT / "mandelbrot_speedup.png", dpi=150)
    plt.close()

    print("Графики сохранены: mandelbrot_time.png, mandelbrot_speedup.png")


if __name__ == "__main__":
    main()
