cmake_minimum_required(VERSION 3.20)

project(Circuit_Analyzer C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)

# Command-line circuit analyzer
add_executable(Circuit_Analyzer
        main.c
        circuits.c
        filters.c
)

# Automated unit tests
add_executable(Circuit_Tests
        tests.c
        circuits.c
        filters.c
)

# Link math library
if(UNIX)
    target_link_libraries(Circuit_Analyzer PRIVATE m)
    target_link_libraries(Circuit_Tests PRIVATE m)
endif()

# Enable automated testing
enable_testing()

add_test(
        NAME CircuitAnalyzerTests
        COMMAND Circuit_Tests
)

# Graphical interface calculation engine
include(Dashboard.cmake)