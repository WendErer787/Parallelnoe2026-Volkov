#include "mandelbrot.h"

#include <cstddef>

static int mandelbrotIterations(float cx, float cy, int maxIterations) {
    float x = 0.0f;
    float y = 0.0f;
    int iteration = 0;

    while (x * x + y * y <= 4.0f && iteration < maxIterations) {
        const float nextX = x * x - y * y + cx;
        y = 2.0f * x * y + cy;
        x = nextX;
        ++iteration;
    }

    return iteration;
}

void mandelbrotSerial(
    float x0, float y0, float x1, float y1,
    int width, int height,
    int startRow, int numRows,
    int maxIterations,
    int output[]
) {
    const float dx = (x1 - x0) / static_cast<float>(width);
    const float dy = (y1 - y0) / static_cast<float>(height);

    for (int row = startRow; row < startRow + numRows; ++row) {
        const float cy = y0 + static_cast<float>(row) * dy;

        for (int column = 0; column < width; ++column) {
            const float cx = x0 + static_cast<float>(column) * dx;
            const std::size_t index = static_cast<std::size_t>(row) *
                                      static_cast<std::size_t>(width) +
                                      static_cast<std::size_t>(column);
            output[index] = mandelbrotIterations(cx, cy, maxIterations);
        }
    }
}
