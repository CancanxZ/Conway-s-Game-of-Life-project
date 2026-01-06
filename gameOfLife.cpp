#include "raylib.h"
#include "logic.hpp"
#include "simulation.hpp"
#include "myPalette.hpp"

int main() {

    constexpr int   screenWidth   =   640,
                    screenHeight  =   360,
                    cellSize      =   16,
                    targetFPS     =   60;

    /*

    Color           customColor[]   = {100,
                                    149,
                                    237,
                                    255}; // Cornflower blue

    */

    InitWindow(screenWidth, screenHeight, "Game of Life");
    SetTargetFPS(targetFPS);

    // Create simulation object
    //GameLogic::Simulation sim(screenWidth / cellSize, screenHeight / cellSize);

    Simulation simulation(screenWidth,screenHeight, cellSize);

    simulation.SetCellValue(3,4,1);

    while (!WindowShouldClose()) {
        // 1. Update Logic
        if (IsMouseButtonDown(MOUSE_LEFT_BUTTON)) {
            int x = GetMouseX() / cellSize;
            int y = GetMouseY() / cellSize;

            // If using your new Grid class:
            // grid.SetCellValue(y, x, 1);

            //sim.SetCell(x, y, true);
        }

        if (IsKeyPressed(KEY_SPACE)) {
            //sim.Step();
        }

        // 2. Drawing (Order Matters!)
        BeginDrawing();
        ClearBackground(myPalette[3]); // Clear FIRST

        simulation.Draw();


        // Draw Living Cells LAST (so they are on top)

        /*
        for (int y = 0; y < sim.height; ++y) {
            for (int x = 0; x < sim.width; ++x) {
                if (sim.IsAlive(x, y)) {
                    DrawRectangle(x * cellSize, y * cellSize, cellSize - 1, cellSize - 1, customColor);
                }
            }
        }
        */

        //DrawText("Left Click : Draw | Space: Step Forward", 10, 10, 20, DARKGRAY);

        EndDrawing();
    }

    CloseWindow();
    return 0;

}