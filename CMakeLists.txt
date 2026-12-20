cmake_minimum_required(VERSION 3.20)

project(Circuit_Analyzer C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)

# Main circuit analyzer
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

enable_testing()

add_test(NAME CircuitAnalyzerTests COMMAND Circuit_Tests)
# GUI calculation engine
add_executable(Circuit_GUI_Filter
        gui_filter.c
        filters.c
)

if(UNIX)
    target_link_libraries(Circuit_GUI_Filter PRIVATE m)
endif()
include(Dashboard.cmake)