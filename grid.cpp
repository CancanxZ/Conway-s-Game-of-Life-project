#include <raylib.h>
#include <fstream>
#include <filesystem>
#include <iomanip>
#include <sstream>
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

void Grid::ExportToCSV(int frame) const
{
    // Create data directory if it doesn't exist
    std::filesystem::create_directories("data");

    // Generate zero-padded filename (e.g., frame_0001.csv)
    std::ostringstream filenameStream;
    filenameStream << "data/frame_" << std::setw(4) << std::setfill('0') << frame << ".csv";
    std::string filename = filenameStream.str();

    std::ofstream outFile(filename);
    if (!outFile.is_open()) {
        // Could add error logging here in the future
        return;
    }

    // Write CSV header
    outFile << "row,col\n";

    // Only export alive cells (sparse format)
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < columns; c++) {
            if (cells[r][c] == 1) {
                outFile << r << "," << c << "\n";
            }
        }
    }

    outFile.close();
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