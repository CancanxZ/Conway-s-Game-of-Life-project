#include <iostream>
#include "raylib.h"
#include "simulation.hpp"
#include "myPalette.hpp"
#include "constants.hpp"

using namespace Config;

int main() {

    InitWindow(screenWidth, screenHeight, title);
    SetTargetFPS(targetFPS);

    Simulation simulation(screenWidth,screenHeight, cellSize);

    while (!WindowShouldClose()) {


        //Inputs

        if (IsMouseButtonDown(MOUSE_LEFT_BUTTON))
        {
            simulation.HandleInput(GetMousePosition(), 1);
        }

        if (IsMouseButtonDown(MOUSE_RIGHT_BUTTON)) {
            simulation.HandleInput(GetMousePosition(), 0);
        }

        if (IsKeyDown(KEY_SPACE))
        {
            simulation.Update();
        }

        //Drawing
        BeginDrawing();

        ClearBackground(myPalette[2]); // <<== Change color of BG here !

        simulation.Draw();

        DrawText("Left Click to draw , Right click to erase & Hold space to simulate", 10, 10, 20, myPalette[3]);
        std::string stats = "Res: " + std::to_string(screenWidth) + "x" +
                    std::to_string(screenHeight) + " | FPS: " +
                    std::to_string(targetFPS);


        DrawText(stats.c_str(), 10, 40, 20, myPalette[1]);

        EndDrawing();
    }

    CloseWindow();
    return 0;

}