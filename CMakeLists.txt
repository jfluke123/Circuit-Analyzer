cmake_minimum_required(VERSION 3.20)
project(Circuit_Analyzer C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)

add_executable(Circuit_Analyzer
        main.c
        circuits.c
        circuits.h
        filters.c
        filters.h
)

if(UNIX)
    target_link_libraries(Circuit_Analyzer PRIVATE m)
endif()