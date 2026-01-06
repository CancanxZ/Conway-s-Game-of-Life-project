#include <raylib.h>
#include "grid.hpp"
#include "myPalette.hpp"

void Grid::Draw() const
{
    for (int row = 0; row < rows; ++row)
    {
        for (int column = 0; column < columns; ++column)
        {
            Color color = cells[row][column]
            ? Color(myPalette[0])
            : Color(myPalette[2]);
            DrawRectangle(column * cellSize, row * cellSize, cellSize - 1, cellSize - 1, color);
        }
    }
}

void Grid::SetCellValue(int row, int column, int value)
{
    if (row >= 0 && row < rows && column >= 0 && column < columns)
    {
        cells[row][column] = value;
    }
}
