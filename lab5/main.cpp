#include "mandelbrot.h"

#include <algorithm>
#include <charconv>
#include <cstdlib>
#include <chrono>
#include <cstddef>
#include <exception>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <limits>
#include <stdexcept>
#include <string>
#include <system_error>
#include <vector>

namespace {

struct Config {
    int width = 800;
    int height = 600;
    int maxIterations = 256;
    int numThreads = 1;
    bool writeImage = true;
};

int parsePositiveInt(const std::string& value, const std::string& option) {
    int result = 0;
    const char* begin = value.data();
    const char* end = begin + value.size();
    const auto [position, error] = std::from_chars(begin, end, result);

    if (error != std::errc{} || position != end || result <= 0) {
        throw std::invalid_argument("Параметр " + option + " должен быть положительным целым числом.");
    }

    return result;
}

void printUsage(const char* programName) {
    std::cout
        << "Использование: " << programName << " [параметры]\n"
        << "  -t <число>   количество потоков (по умолчанию 1)\n"
        << "  -w <число>   ширина изображения (по умолчанию 800)\n"
        << "  -h <число>   высота изображения (по умолчанию 600)\n"
        << "  -i <число>   максимальное число итераций (по умолчанию 256)\n"
        << "  --no-output  не сохранять PPM-файл\n"
        << "  --help       показать эту справку\n";
}

Config parseArguments(int argc, char* argv[]) {
    Config config;

    for (int index = 1; index < argc; ++index) {
        const std::string argument = argv[index];

        if (argument == "--help") {
            printUsage(argv[0]);
            std::exit(0);
        }

        if (argument == "--no-output") {
            config.writeImage = false;
            continue;
        }

        if (argument == "-t" || argument == "-w" || argument == "-h" || argument == "-i") {
            if (index + 1 >= argc) {
                throw std::invalid_argument("После параметра " + argument + " необходимо указать значение.");
            }

            const int value = parsePositiveInt(argv[++index], argument);

            if (argument == "-t") {
                config.numThreads = value;
            } else if (argument == "-w") {
                config.width = value;
            } else if (argument == "-h") {
                config.height = value;
            } else {
                config.maxIterations = value;
            }

            continue;
        }

        throw std::invalid_argument("Неизвестный параметр: " + argument);
    }

    const std::size_t width = static_cast<std::size_t>(config.width);
    const std::size_t height = static_cast<std::size_t>(config.height);

    if (height != 0 && width > std::numeric_limits<std::size_t>::max() / height) {
        throw std::length_error("Размер изображения слишком велик.");
    }

    const std::size_t pixelCount = width * height;
    if (pixelCount > std::vector<int>().max_size() ||
        pixelCount > std::vector<unsigned char>().max_size() / 3 ||
        pixelCount > static_cast<std::size_t>(std::numeric_limits<std::streamsize>::max()) / 3) {
        throw std::length_error("Размер изображения слишком велик.");
    }

    return config;
}

bool writePPM(
    const std::filesystem::path& filename,
    int width,
    int height,
    const std::vector<int>& output,
    int maxIterations
) {
    std::ofstream file(filename, std::ios::binary);
    if (!file) {
        std::cerr << "Не удалось открыть файл: " << filename.string() << '\n';
        return false;
    }

    file << "P6\n" << width << ' ' << height << "\n255\n";

    std::vector<unsigned char> pixels(output.size() * 3);
    for (std::size_t index = 0; index < output.size(); ++index) {
        const auto value = static_cast<unsigned char>(
            255LL * output[index] / maxIterations
        );
        pixels[index * 3] = value;
        pixels[index * 3 + 1] = value;
        pixels[index * 3 + 2] = value;
    }

    file.write(
        reinterpret_cast<const char*>(pixels.data()),
        static_cast<std::streamsize>(pixels.size())
    );
    file.close();

    if (!file) {
        std::cerr << "Ошибка при записи файла: " << filename.string() << '\n';
        return false;
    }

    return true;
}

}

int main(int argc, char* argv[]) {
    try {
        const Config config = parseArguments(argc, argv);
        const int actualThreads = std::min(config.numThreads, config.height);
        std::vector<int> output(
            static_cast<std::size_t>(config.width) * static_cast<std::size_t>(config.height)
        );

        const float x0 = -2.0f;
        const float y0 = -1.0f;
        const float x1 = 1.0f;
        const float y1 = 1.0f;

        const auto start = std::chrono::steady_clock::now();

        if (actualThreads == 1) {
            mandelbrotSerial(
                x0, y0, x1, y1,
                config.width, config.height,
                0, config.height,
                config.maxIterations,
                output.data()
            );
        } else {
            mandelbrotThread(
                actualThreads,
                x0, y0, x1, y1,
                config.width, config.height,
                config.maxIterations,
                output.data()
            );
        }

        const auto end = std::chrono::steady_clock::now();
        const std::chrono::duration<double, std::milli> elapsed = end - start;

        std::cout << std::fixed << std::setprecision(3)
                  << "Time: " << elapsed.count() << " ms\n";
        std::cout << "Threads: " << actualThreads << '\n';

        if (config.writeImage) {
            const std::filesystem::path filename =
                "mandelbrot_t" + std::to_string(actualThreads) + ".ppm";

            if (!writePPM(
                    filename,
                    config.width,
                    config.height,
                    output,
                    config.maxIterations
                )) {
                return 1;
            }

            std::cout << "Сохранено: " << filename.string() << '\n';
        }

        return 0;
    } catch (const std::exception& error) {
        std::cerr << "Ошибка: " << error.what() << '\n';
        printUsage(argv[0]);
        return 2;
    }
}
