#pragma once
#include <vector>

class Grid {

private:
    int rows;
    int columns;
    int cellSize;
    std::vector<std::vector<int>> cells;


public:
    Grid(int width, int height, int cellSize);

    int getRows() const { return rows; }
    int getColumns() const { return columns; }
    int getCellSize() const { return cellSize; }

    bool IsWithinBounds(int row, int column) const;

    int GetRows() {return rows; };
    int GetColumns() {return columns; };

    int GetCellValue(int row, int col) const;

    void SetCellValue(int row, int col, int value);
    void Draw() const;
    void FillRandom();

    void ExportToCSV(int frame) const;
};