#include "logic.hpp"

namespace GameLogic
{

    // Constructor: Initialize a flat 1D vector with all 'false' (dead)
    Simulation::Simulation(int w, int h) : width(w), height(h)
    {
        grid.assign(w * h, false);
    }

    // Helper: Convert (x, y) to a 1D index and return state
    bool Simulation::IsAlive(int x, int y) const {
        if (x < 0 || x >= width || y < 0 || y >= height) return false;
        return grid[y * width + x];
    }

    // Helper: Change a cell state
    void Simulation::SetCell(int x, int y, bool state) {
        if (x >= 0 && x < width && y >= 0 && y < height) {
            grid[y * width + x] = state;
        }
    }

    // --- YOUR ASSIGNMENT STARTS HERE ---

    int Simulation::CountNeighbors(int x, int y) const
    {
        int count = 0;
        // TODO: Loop through the 8 neighbors of (x,y)
        // Hint: Use two for-loops from -1 to 1


        return count;
    }

    void Simulation::Step() {
        // TODO: 1. Create a "nextGrid" vector the same size as "grid"
        // TODO: 2. Loop through every cell
        // TODO: 3. Use CountNeighbors() to get the count
        // TODO: 4. Apply Conway's 4 rules to set nextGrid
        // TODO: 5. Set grid = nextGrid
    }
}