add_executable(Circuit_Dashboard dashboard_engine.c circuits.c filters.c)
if(UNIX)
    target_link_libraries(Circuit_Dashboard PRIVATE m)
endif()
