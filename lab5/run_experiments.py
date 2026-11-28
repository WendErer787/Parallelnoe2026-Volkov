import csv
import re
import statistics
import subprocess
import sys
from pathlib import Path

SIZES = [
    (800, 600, "800x600"),
    (1600, 1200, "1600x1200"),
    (1920, 1080, "1920x1080"),
]
THREAD_COUNTS = [1, 2, 4, 8, 16]
REPEATS = 3
ROOT = Path(__file__).resolve().parent


def find_executable():
    candidates = [
        ROOT / "build" / "release" / "Release" / "mandelbrot.exe",
        ROOT / "build" / "release" / "mandelbrot.exe",
        ROOT / "build" / "release" / "mandelbrot",
    ]

    for candidate in candidates:
        if candidate.is_file():
            return candidate

    build_dir = ROOT / "build" / "release"
    if build_dir.is_dir():
        matches = [
            path for path in build_dir.rglob("mandelbrot*")
            if path.is_file() and path.suffix.lower() in ("", ".exe")
        ]
        if matches:
            return matches[0]

    return None


def measure(executable, width, height, threads):
    command = [
        str(executable),
        "-w", str(width),
        "-h", str(height),
        "-t", str(threads),
        "--no-output",
    ]
    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    match = re.search(r"Time:\s*([0-9]+(?:\.[0-9]+)?)\s*ms", result.stdout)

    if match is None:
        raise RuntimeError(
            "Не удалось найти время выполнения в выводе программы:\n"
            + result.stdout
            + result.stderr
        )

    return float(match.group(1))


def main():
    executable = find_executable()
    if executable is None:
        sys.exit(
            "Не найден исполняемый файл. Сначала выполните:\n"
            "  cmake --preset release\n"
            "  cmake --build --preset release"
        )

    print(f"Исполняемый файл: {executable.relative_to(ROOT)}")
    results = []

    try:
        for width, height, label in SIZES:
            for threads in THREAD_COUNTS:
                measure(executable, width, height, threads)
                times = [
                    measure(executable, width, height, threads)
                    for _ in range(REPEATS)
                ]
                median_time = statistics.median(times)
                results.append((label, width, height, threads, median_time))
                print(
                    f"{label}, потоков: {threads:2d}, "
                    f"медианное время: {median_time:8.3f} мс"
                )
    except (OSError, subprocess.CalledProcessError, RuntimeError) as error:
        sys.exit(f"Ошибка эксперимента: {error}")

    output_file = ROOT / "results_mandelbrot.csv"
    with output_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["resolution", "width", "height", "threads", "time_ms"])
        writer.writerows(results)

    print(f"Результаты сохранены: {output_file.name}")


if __name__ == "__main__":
    main()
