#include <raylib.h>
#include "grid.hpp"
#include "myPalette.hpp"

// Move your constructor logic here too if you want to be truly Orthodox!
Grid::Grid(int width, int height, int cellSize)
    : columns(width / cellSize),
      rows(height / cellSize),
      cellSize(cellSize),
      cells(rows, std::vector<int>(columns, 0))
{}

void Grid::Draw() const {
    for (int row = 0; row < rows; ++row) {
        for (int column = 0; column < columns; ++column) {
            Color color = cells[row][column] ? myPalette[1] : myPalette[2];
            DrawRectangle(column * cellSize, row * cellSize, cellSize - 1, cellSize - 1, color);
        }
    }
}

void Grid::FillRandom()
{
    for (int row = 0; row < rows; ++row)
    {
        for (int column = 0; column < columns; ++column)
        {
            int randomValue = GetRandomValue(0,4);
            cells[row][column] = (randomValue == 4) ? 1 : 0;
        }
    }
}

bool Grid::IsWithinBounds(int row, int column) const
{
    if (row >= 0 && row < rows && column >= 0 && column < columns)
    {
        return true;
    }
    return false;
}

int Grid::GetCellValue(int row, int column) const
{
    if (IsWithinBounds(row, column))
    {
        return cells[row][column];
    }
    return 0;
}

void Grid::SetCellValue(int row, int column, int value)
{
    if (IsWithinBounds(row, column))
    {
        cells[row][column] = value;
    }
}