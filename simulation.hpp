#pragma once
#include "grid.hpp"
#include "raylib.h"

class Simulation
{
    private:
        Grid grid;
        Grid tempGrid;

    public:

        Simulation(int width, int height, int cellSize)
        : grid(width, height, cellSize), tempGrid(width, height, cellSize) {} ;

        void Draw();
        void SetCellValue(int row, int column, int value);
        void HandleInput(Vector2 mousePos);

        int CountLiveNeighbours(int row,int column);

        void Update();


};
