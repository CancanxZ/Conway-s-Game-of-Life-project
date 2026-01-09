#include <iostream>
#include "raylib.h"
#include "simulation.hpp"
#include "myPalette.hpp"
#include "constants.hpp"

using namespace Config;

int main() {

    InitWindow(screenWidth, screenHeight, title);
    SetTargetFPS(targetFPS);

    // Create simulation object
    //GameLogic::Simulation sim(screenWidth / cellSize, screenHeight / cellSize);

    Simulation simulation(screenWidth,screenHeight, cellSize);

    /*
    //testings
    simulation.SetCellValue(5,79,1);
    simulation.SetCellValue(6,0,1);
    simulation.SetCellValue(5,0,1);
    simulation.SetCellValue(4,0,1);

    std::cout << simulation.CountLiveNeighbours(5,79) << std::endl;
    */

    while (!WindowShouldClose()) {
        // 1. Update Logic
        if (IsMouseButtonDown(MOUSE_LEFT_BUTTON)) {
            simulation.HandleInput(GetMousePosition());

            // If using your new Grid class:
            // grid.SetCellValue(y, x, 1);

            //sim.SetCell(x, y, true);
        }

        if (IsKeyPressed(KEY_SPACE)) {
            //sim.Step();
        }

        // 2. Drawing (Order Matters!)
        BeginDrawing();

        ClearBackground(myPalette[2]); // <<== Change color of BG here !

        simulation.Draw();

        DrawText("Left Click : Draw ", 10, 10, 20, myPalette[4]);

        EndDrawing();
    }

    CloseWindow();
    return 0;

}