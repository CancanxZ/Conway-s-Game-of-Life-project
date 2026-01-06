cmake_minimum_required(VERSION 3.20)
project(GameOfLife CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_POLICY_VERSION_MINIMUM 3.5)

if(POLICY CMP0135)
    cmake_policy(SET CMP0135 NEW)
endif()

include(FetchContent)
FetchContent_Declare(
  raylib
  URL https://github.com/raysan5/raylib/archive/refs/tags/5.0.tar.gz
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE 
)
FetchContent_MakeAvailable(raylib)

add_executable(
        GameOfLife

        gameOfLife.cpp

        logic.cpp
        logic.hpp

        grid.cpp
        grid.hpp

        simulation.cpp
        simulation.hpp

        myPalette.hpp
)

target_link_libraries(GameOfLife raylib)