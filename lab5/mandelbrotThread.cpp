#include "mandelbrot.h"

#include <algorithm>
#include <exception>
#include <thread>
#include <vector>

namespace {

void workerThreadStart(
    float x0, float y0, float x1, float y1,
    int width, int height,
    int startRow, int numRows,
    int maxIterations,
    int output[]
) {
    mandelbrotSerial(
        x0, y0, x1, y1,
        width, height,
        startRow, numRows,
        maxIterations,
        output
    );
}

}

void mandelbrotThread(
    int numThreads,
    float x0, float y0, float x1, float y1,
    int width, int height,
    int maxIterations,
    int output[]
) {
    const int threadCount = std::min(numThreads, height);
    const int baseRows = height / threadCount;
    const int extraRows = height % threadCount;

    std::vector<std::thread> threads;
    threads.reserve(static_cast<std::size_t>(threadCount));

    int startRow = 0;

    try {
        for (int index = 0; index < threadCount; ++index) {
            const int numRows = baseRows + (index < extraRows ? 1 : 0);

            threads.emplace_back(
                workerThreadStart,
                x0, y0, x1, y1,
                width, height,
                startRow, numRows,
                maxIterations,
                output
            );

            startRow += numRows;
        }
    } catch (...) {
        for (auto& thread : threads) {
            if (thread.joinable()) {
                thread.join();
            }
        }
        throw;
    }

    for (auto& thread : threads) {
        thread.join();
    }
}
