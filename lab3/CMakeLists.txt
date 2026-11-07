cmake_minimum_required(VERSION 3.20)
project(lab3 CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

if(MSVC)
    add_compile_options($<$<CONFIG:Release>:/O2>)
    add_compile_options($<$<CONFIG:Release>:/W3>)
else()
    add_compile_options($<$<CONFIG:Release>:-O2>)
endif()

find_package(MPI REQUIRED)

add_executable(lab3 matrix_mul_mpi.cpp)
target_link_libraries(lab3 PRIVATE MPI::MPI_CXX)