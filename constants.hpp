#pragma once
#include <string>

namespace Config
{
    constexpr int   screenWidth   =   640 * 2,
                    screenHeight  =   360 * 2,
                    cellSize      =   16,
                    targetFPS     =   60;

    constexpr auto  title         =  "Game of Life";

}typedef const char* StringPtr;
