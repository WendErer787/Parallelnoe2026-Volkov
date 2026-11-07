#include <iostream>
#include <fstream>
#include <vector>
#include <chrono>
#include <string>
#include <iomanip>
#include <mpi.h>

std::vector<std::vector<int>> readMatrix(const std::string& filepath, int& n) {
    std::vector<std::vector<int>> matrix;
    std::ifstream file(filepath);
    if (!file.is_open()) {
        std::cout << "Error open file: " << filepath << "\n";
        return matrix;
    }
    file >> n;
    matrix.assign(n, std::vector<int>(n, 0));
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j)
            file >> matrix[i][j];
    return matrix;
}

void writeMatrix(const std::string& filepath,
                 const std::vector<std::vector<int>>& matrix) {
    std::ofstream file(filepath);
    if (!file.is_open()) {
        std::cout << "Error create file: " << filepath << "\n";
        return;
    }
    const int n = static_cast<int>(matrix.size());
    file << n << "\n";
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            file << matrix[i][j];
            if (j + 1 < n) file << ' ';
        }
        file << '\n';
    }
}

std::vector<int> flatten(const std::vector<std::vector<int>>& mat, int n) {
    std::vector<int> flat(n * n);
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j)
            flat[i * n + j] = mat[i][j];
    return flat;
}

std::vector<std::vector<int>> unflatten(const std::vector<int>& flat, int n) {
    std::vector<std::vector<int>> mat(n, std::vector<int>(n, 0));
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j)
            mat[i][j] = flat[i * n + j];
    return mat;
}

std::vector<int> multiply_local(const std::vector<int>& local_A,
                                const std::vector<int>& B,
                                int local_rows,
                                int n) {
    std::vector<int> local_C(local_rows * n, 0);
    for (int i = 0; i < local_rows; ++i) {
        for (int k = 0; k < n; ++k) {
            const int aik = local_A[i * n + k];
            for (int j = 0; j < n; ++j) {
                local_C[i * n + j] += aik * B[k * n + j];
            }
        }
    }
    return local_C;
}

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);

    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    std::string s = (argc > 1) ? argv[1] : "2000";

    int n = 0;
    std::vector<std::vector<int>> A, B, C;

    if (rank == 0) {
        A = readMatrix("data/A" + s + ".txt", n);
        B = readMatrix("data/B" + s + ".txt", n);
        if (A.size() != B.size() || A.empty() || B.empty()) {
            std::cout << "Size matrix don't saim or not-create\n";
            MPI_Abort(MPI_COMM_WORLD, 1);
        }
    }

    MPI_Bcast(&n, 1, MPI_INT, 0, MPI_COMM_WORLD);

    std::vector<int> counts(size), displs(size);
    int base = n / size;
    int rem  = n % size;
    for (int p = 0; p < size; ++p) {
        int rows = base + (p < rem ? 1 : 0);
        counts[p] = rows * n;
    }
    displs[0] = 0;
    for (int p = 1; p < size; ++p)
        displs[p] = displs[p - 1] + counts[p - 1];

    int local_rows = counts[rank] / n;
    std::vector<int> local_A(counts[rank]);
    std::vector<int> flat_A;
    if (rank == 0) flat_A = flatten(A, n);

    MPI_Scatterv(rank == 0 ? flat_A.data() : nullptr,
                 counts.data(), displs.data(), MPI_INT,
                 local_A.data(), counts[rank], MPI_INT,
                 0, MPI_COMM_WORLD);

    std::vector<int> flat_B(n * n);
    if (rank == 0) flat_B = flatten(B, n);
    MPI_Bcast(flat_B.data(), n * n, MPI_INT, 0, MPI_COMM_WORLD);

    double start_time = 0, end_time = 0;
    if (rank == 0) start_time = MPI_Wtime();

    std::vector<int> local_C = multiply_local(local_A, flat_B, local_rows, n);

    std::vector<int> flat_C;
    if (rank == 0) flat_C.resize(n * n);
    MPI_Gatherv(local_C.data(), counts[rank], MPI_INT,
                rank == 0 ? flat_C.data() : nullptr,
                counts.data(), displs.data(), MPI_INT,
                0, MPI_COMM_WORLD);

    if (rank == 0) {
        end_time = MPI_Wtime();
        C = unflatten(flat_C, n);
        writeMatrix("data/C" + s + ".txt", C);
        std::cout << "Size: " << n << "x" << n << "\n";
        std::cout << "Processes: " << size << "\n";
        std::cout << "Time: " << std::fixed << std::setprecision(3)
                  << (end_time - start_time) * 1000.0 << " ms\n";
    }

    MPI_Finalize();
    return 0;
}