#include "raylib.h"
#include "logic.hpp"
#include "grid.hpp"

int main() {

    constexpr int   screenWidth   =   640,
                    screenHeight  =   360,
                    cellSize      =   16,
                    targetFPS     =   60;

    Color           customColor   = {100,
                                    149,
                                    237,
                                    255}; // Cornflower blue

    InitWindow(screenWidth, screenHeight, "Game of Life");

    SetTargetFPS(targetFPS);

    Grid grid{screenWidth,screenHeight,cellSize};
    grid.SetCellValue(0, 0, 1);

    // Create simulation object
    GameLogic::Simulation sim(screenWidth / cellSize, screenHeight / cellSize);

    while (!WindowShouldClose()) {
        // 1. Update Logic
        if (IsMouseButtonDown(MOUSE_LEFT_BUTTON)) {
            int x = GetMouseX() / cellSize;
            int y = GetMouseY() / cellSize;

            // If using your new Grid class:
            // grid.SetCellValue(y, x, 1);

            sim.SetCell(x, y, true);
        }

        if (IsKeyPressed(KEY_SPACE)) {
            sim.Step();
        }

        // 2. Drawing (Order Matters!)
        BeginDrawing();
        ClearBackground(RAYWHITE); // Clear FIRST

        grid.Draw(); // Draw Grid SECOND

        // Draw Living Cells LAST (so they are on top)
        for (int y = 0; y < sim.height; ++y) {
            for (int x = 0; x < sim.width; ++x) {
                if (sim.IsAlive(x, y)) {
                    DrawRectangle(x * cellSize, y * cellSize, cellSize - 1, cellSize - 1, customColor);
                }
            }
        }

        //DrawText("Left Click : Draw | Space: Step Forward", 10, 10, 20, DARKGRAY);
        EndDrawing();
    }

    CloseWindow();
    return 0;
}