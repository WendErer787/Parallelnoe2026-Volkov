#include <iostream>
#include <fstream>
#include <vector>
#include <chrono>
#include <string>
#include <iomanip>
#include <cuda_runtime.h>

#define TILE_SIZE 64

__global__ void matrixMulTiled(const int* A, const int* B, int* C, int N) {
    // Выделяем разделяемую память для текущего блока
    __shared__ int As[TILE_SIZE][TILE_SIZE];
    __shared__ int Bs[TILE_SIZE][TILE_SIZE];

    int bx = blockIdx.x;
    int by = blockIdx.y;
    int tx = threadIdx.x;
    int ty = threadIdx.y;

    int row = by * TILE_SIZE + ty;
    int col = bx * TILE_SIZE + tx;

    int sum = 0;

    for (int m = 0; m < (N + TILE_SIZE - 1) / TILE_SIZE; ++m) {
            
        if (row < N && (m * TILE_SIZE + tx) < N)
            As[ty][tx] = A[row * N + m * TILE_SIZE + tx];
        else
            As[ty][tx] = 0;

        if ((m * TILE_SIZE + ty) < N && col < N)
            Bs[ty][tx] = B[(m * TILE_SIZE + ty) * N + col];
        else
            Bs[ty][tx] = 0;

        __syncthreads();

        for (int k = 0; k < TILE_SIZE; ++k) {
            sum += As[ty][k] * Bs[k][tx];
        }

        __syncthreads();
    }

    if (row < N && col < N) {
        C[row * N + col] = sum;
    }
}

std::vector<int> readMatrix(const std::string& filepath, int& n) {
    std::ifstream file(filepath);
    file >> n;
    std::vector<int> mat(n * n);
    for (int i = 0; i < n * n; ++i) file >> mat[i];
    return mat;
}

void writeMatrix(const std::string& filepath, const std::vector<int>& mat, int n) {
    std::ofstream file(filepath);
    file << n << "\n";
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            file << mat[i * n + j] << (j + 1 < n ? " " : "");
        }
        file << "\n";
    }
}

int main(int argc, char** argv) {
    std::string s = (argc > 1) ? argv[1] : "2000";
    int N = 0;

    auto h_A = readMatrix("data/A" + s + ".txt", N);
    auto h_B = readMatrix("data/B" + s + ".txt", N);
    if (N == 0) { std::cout << "Error reading matrices\n"; return 1; }

    size_t bytes = N * N * sizeof(int);
    std::vector<int> h_C(N * N);

    int *d_A, *d_B, *d_C;
    cudaMalloc(&d_A, bytes);
    cudaMalloc(&d_B, bytes);
    cudaMalloc(&d_C, bytes);

    cudaMemcpy(d_A, h_A.data(), bytes, cudaMemcpyHostToDevice);
    cudaMemcpy(d_B, h_B.data(), bytes, cudaMemcpyHostToDevice);

    dim3 threadsPerBlock(TILE_SIZE, TILE_SIZE);
    dim3 blocksPerGrid((N + TILE_SIZE - 1) / TILE_SIZE, (N + TILE_SIZE - 1) / TILE_SIZE);

    cudaEvent_t start, stop;
    cudaEventCreate(&start);
    cudaEventCreate(&stop);

    cudaEventRecord(start);
    matrixMulTiled<<<blocksPerGrid, threadsPerBlock>>>(d_A, d_B, d_C, N);
    cudaEventRecord(stop);

    cudaEventSynchronize(stop);
    float ms = 0;
    cudaEventElapsedTime(&ms, start, stop);

    cudaMemcpy(h_C.data(), d_C, bytes, cudaMemcpyDeviceToHost);

    writeMatrix("data/C" + s + ".txt", h_C, N);

    std::cout << "Size: " << N << "x" << N << "\n";
    std::cout << "Tile Size: " << TILE_SIZE << "\n";
    std::cout << "Time: " << std::fixed << std::setprecision(3) << ms << " ms\n";

    cudaFree(d_A); cudaFree(d_B); cudaFree(d_C);
    return 0;
}