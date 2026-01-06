cmake_minimum_required(VERSION 3.20)
project(GameOfLife CXX)

set(CMAKE_CXX_STANDARD 20)

# FIX 1: Tell CMake to allow older projects (like Raylib) to configure anyway
set(CMAKE_POLICY_VERSION_MINIMUM 3.5)

# FIX 2: Resolve the DOWNLOAD_EXTRACT_TIMESTAMP warning (Policy CMP0135)
if(POLICY CMP0135)
    cmake_policy(SET CMP0135 NEW)
endif()

include(FetchContent)
FetchContent_Declare(
  raylib
  URL https://github.com/raysan5/raylib/archive/refs/tags/5.0.tar.gz
  # FIX 3: Explicitly handle timestamps for the download
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE 
)
FetchContent_MakeAvailable(raylib)

add_executable(GameOfLife gameOfLife.cpp logic.cpp logic.hpp grid.hpp grid.cpp)
target_link_libraries(GameOfLife raylib)