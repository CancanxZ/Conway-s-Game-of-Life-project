#pragma once
#include <vector>

namespace GameLogic
{
    struct Simulation
    {
        int width;
        int height;
        std::vector<bool> grid;

        Simulation(int w, int h);

        // Helper functions for the visualization to use
        [[nodiscard]] bool IsAlive(int x, int y) const;
        void SetCell(int x, int y, bool state);

        // The core logic functions
        void Step();
        [[nodiscard]] int CountNeighbors(int x, int y) const;
    };
}