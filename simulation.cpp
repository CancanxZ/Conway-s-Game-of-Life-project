#include <vector>
#include <utility>
#include "simulation.hpp"
#include "grid.hpp"
#include "raylib.h"
#include "myPalette.hpp"


void Simulation::Draw() {

    grid.Draw(); // Draw the lines first

    for (int r = 0; r < grid.getRows(); r++) {
        for (int c = 0; c < grid.getColumns(); c++) {
            if (grid.GetCellValue(r, c) == 1) {
                DrawRectangle(
                    c * grid.getCellSize(),
                    r * grid.getCellSize(),
                    grid.getCellSize() - 1,
                    grid.getCellSize() - 1,
                    myPalette[0]                   // <<=== Change cell color here!
                );
            }
        }
    }
}

void Simulation::SetCellValue(int row, int column, int value)
{
    grid.SetCellValue(row, column, value);
}

void Simulation::HandleInput(Vector2 mousePos, int value)
{
    int row = mousePos.y / grid.getCellSize();
    int col = mousePos.x / grid.getCellSize();

    if (row >= 0 && row < grid.getRows() && col >= 0 && col < grid.getColumns())
    {
        grid.SetCellValue(row, col, value);
    }
}

int Simulation::CountLiveNeighbours(int row, int column)
{
    int liveNeighbours = 0;
    std::vector<std::pair<int,int>> neighboursOffsets =
    {
        {-1,0}  , // Directly above
        {1,0}   , // Directly below
        {0, -1} , // To the left
        {0,1}   , // to the right
        {-1,-1} , // Diagonal upper left
        {-1,1}  , // Diagonal upper right
        {1,-1}  , // Diagonal lower left
        {1,1}     // Diagonal lower right
    };

    for (const auto& neighbour : neighboursOffsets)
    {
        int neighbourRow = (row + neighbour.first + grid.GetRows()) % grid.getRows();
        int neighbourColumn = (column + neighbour.second + grid.GetColumns()) % grid.getColumns();

        liveNeighbours += grid.GetCellValue(neighbourRow, neighbourColumn);
    }
    return liveNeighbours;
}

void Simulation::Update()
{
    for (int row = 0; row < grid.getRows(); row++)
    {
        for (int column = 0; column < grid.getColumns(); column++)
        {
            int liveNeighbours = CountLiveNeighbours(row, column);
            int cellValue = grid.GetCellValue(row, column);

            //Rules
            if (cellValue )
            {
                if (liveNeighbours > 3 || liveNeighbours < 2)
                {
                    tempGrid.SetCellValue(row, column, 0);
                }
                else
                {
                    tempGrid.SetCellValue(row, column, 1);
                }
            }
            else
            {
                if (liveNeighbours == 3)
                {
                    tempGrid.SetCellValue(row, column, 1);
                }
                else
                {
                    tempGrid.SetCellValue(row, column, 0);
                }
            }
        }
    }

    grid = tempGrid;

    // Export current frame to CSV
    grid.ExportToCSV(currentFrame);
    currentFrame++;

}