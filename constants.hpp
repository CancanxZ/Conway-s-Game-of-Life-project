#pragma once
#include <string>

namespace Config
{
    constexpr int   screenWidth   =   640 * 2,
                    screenHeight  =   360 * 2,
                    cellSize      =   8,
                    targetFPS     =   12;

    constexpr auto  title         =  "Game of Life";

}typedef const char* StringPtr;
