#pragma once
#include <vector>

class Grid {
public:

    Grid(int width, int height, int cellSize)
        : columns(width / cellSize),
          rows(height / cellSize),
          cellSize(cellSize),
          cells(rows, std::vector<int>(columns, 0))
    {}

    void Draw() const;
    void SetCellValue(int row, int col, int value);
    int GetCellValue(int row, int col) const;

private:
    int rows;
    int columns;
    int cellSize;
    std::vector<std::vector<int>> cells;
};