cmake_minimum_required(VERSION 3.21)
project(mandelbrot_lab LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(Threads REQUIRED)

add_executable(mandelbrot
    main.cpp
    mandelbrotSerial.cpp
    mandelbrotThread.cpp
)

target_link_libraries(mandelbrot PRIVATE Threads::Threads)

if(MSVC)
    target_compile_options(mandelbrot PRIVATE /O2 /W4 /utf-8)
else()
    target_compile_options(mandelbrot PRIVATE -O3 -Wall -Wextra -Wpedantic)
endif()
