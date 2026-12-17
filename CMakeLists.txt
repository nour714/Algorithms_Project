cmake_minimum_required(VERSION 3.16)
project(ArabicStringMatchingStudy LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(MSVC)
    add_compile_options(/O2 /W4 /utf-8)
else()
    add_compile_options(-O3 -march=native -Wall -Wextra)
endif()

include_directories(${CMAKE_SOURCE_DIR}/include)

add_executable(test_correctness src/test_correctness.cpp)
add_executable(bench src/main_bench.cpp)
add_executable(case_studies src/case_studies.cpp)
