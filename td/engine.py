"""
Core Conway's Game of Life simulation engine (NumPy port of C++ Grid + Simulation).
Pure logic — no TouchDesigner imports, so it can be tested or reused anywhere.
"""

import numpy as np
import config


class GameOfLifeEngine:
    def __init__(self, height=config.DEFAULT_HEIGHT, width=config.DEFAULT_WIDTH):
        self.height = int(height)
        self.width = int(width)
        self.grid = np.zeros((self.height, self.width), dtype=np.uint8)
        self.age = np.zeros((self.height, self.width), dtype=np.float32)
        self.trail = np.zeros((self.height, self.width), dtype=np.float32)
        self.last_step_frame = -999999
        self.generation = 0

    def resize_if_needed(self, height, width):
        height, width = int(height), int(width)
        if self.grid.shape != (height, width):
            self.height = height
            self.width = width
            self.grid = np.zeros((height, width), dtype=np.uint8)
            self.age = np.zeros((height, width), dtype=np.float32)
            self.trail = np.zeros((height, width), dtype=np.float32)
            self.last_step_frame = -999999
            self.generation = 0

    def clear(self):
        self.grid.fill(0)
        self.age.fill(0.0)
        self.trail.fill(0.0)
        self.generation = 0

    def fill_random(self, density=config.DEFAULT_SEED_DENSITY):
        prob = float(density) * 0.35
        self.grid = (np.random.random((self.height, self.width)) < prob).astype(np.uint8)
        self.age = self.grid.astype(np.float32) * 0.15
        self.trail = self.grid.astype(np.float32)
        self.generation = 0

    def seed_from_rgba(self, rgba_array, threshold=config.DEFAULT_THRESHOLD, density=config.DEFAULT_SEED_DENSITY):
        if rgba_array is None or rgba_array.size == 0:
            return

        arr = rgba_array.astype(np.float32)
        if arr.max() > 1.5:
            arr = arr / 255.0

        # Luminance mask (works for Text TOPs and scanned textures alike)
        lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
        mask = lum > float(threshold)

        density = float(density)
        if density < 0.999:
            mask = mask & (np.random.random(mask.shape) < density)

        self.grid = mask.astype(np.uint8)
        self.age = self.grid.astype(np.float32) * 0.15
        self.trail = self.grid.astype(np.float32)
        self.generation = 0

    def step(self, decay=config.DEFAULT_DECAY, age_growth=config.AGE_GROWTH_RATE):
        grid = self.grid

        # Exact toroidal 8-neighbor count (matches C++ Simulation::CountLiveNeighbours)
        neighbors = (
            np.roll(np.roll(grid, -1, axis=0), -1, axis=1) +
            np.roll(grid, -1, axis=0) +
            np.roll(np.roll(grid, -1, axis=0),  1, axis=1) +
            np.roll(grid, -1, axis=1) +
            np.roll(grid,  1, axis=1) +
            np.roll(np.roll(grid,  1, axis=0), -1, axis=1) +
            np.roll(grid,  1, axis=0) +
            np.roll(np.roll(grid,  1, axis=0),  1, axis=1)
        )

        born = (grid == 0) & (neighbors == 3)
        survive = (grid == 1) & ((neighbors == 2) | (neighbors == 3))
        new_grid = (born | survive).astype(np.uint8)

        # Cell age climbs while alive, resets on death
        self.age = np.where(
            new_grid == 1,
            np.minimum(self.age + float(age_growth), 1.0),
            0.0,
        ).astype(np.float32)

        # Fading memory trail
        self.trail = np.maximum(
            self.trail * float(decay),
            new_grid.astype(np.float32),
        ).astype(np.float32)

        self.grid = new_grid
        self.generation += 1

    def apply_brush(self, u, v, radius=config.DEFAULT_BRUSH_SIZE, draw=False, erase=False):
        if not draw and not erase:
            return

        radius = max(1, int(radius))
        cx = int(np.clip(float(u) * (self.width - 1), 0, self.width - 1))
        cy = int(np.clip(float(v) * (self.height - 1), 0, self.height - 1))

        y0, y1 = max(0, cy - radius), min(self.height, cy + radius + 1)
        x0, x1 = max(0, cx - radius), min(self.width, cx + radius + 1)
        yy, xx = np.ogrid[y0:y1, x0:x1]
        circle = ((yy - cy) ** 2 + (xx - cx) ** 2) <= (radius ** 2)

        if draw:
            patch = circle & (np.random.random(circle.shape) < config.BRUSH_DRAW_DENSITY)
            self.grid[y0:y1, x0:x1][patch] = 1
            self.trail[y0:y1, x0:x1][patch] = 1.0
        elif erase:
            self.grid[y0:y1, x0:x1][circle] = 0
            self.age[y0:y1, x0:x1][circle] = 0.0
