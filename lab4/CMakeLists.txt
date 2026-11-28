cmake_minimum_required(VERSION 4.2)
project(lab4 LANGUAGES CXX CUDA)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(CMAKE_CUDA_ARCHITECTURES 120) 

find_package(CUDAToolkit REQUIRED)

add_executable(lab4 matrix_mul_cuda.cu)
target_link_libraries(lab4 PRIVATE CUDA::cudart)