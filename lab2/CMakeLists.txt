cmake_minimum_required(VERSION 4.2)
project(lab2 CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(OpenMP REQUIRED)

if(MSVC)
    add_compile_options($<$<CONFIG:Release>:/O2>)
    add_compile_options($<$<CONFIG:Release>:/W3>)
else()
    add_compile_options($<$<CONFIG:Release>:-O2>)
endif()

add_executable(lab2 matrix_mul.cpp)
if(OpenMP_CXX_FOUND)
    target_link_libraries(lab2 PRIVATE OpenMP::OpenMP_CXX)
endif()