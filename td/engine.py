"""
Core Conway's Game of Life simulation engine (NumPy port of C++ Grid + Simulation)
with integrated WordField support for ASCII / typographic emergence.
Pure logic — no TouchDesigner imports.
"""

import numpy as np
import config
import word_field


class GameOfLifeEngine:
    def __init__(self, height=config.DEFAULT_HEIGHT, width=config.DEFAULT_WIDTH):
        self.height = int(height)
        self.width = int(width)
        self.grid = np.zeros((self.height, self.width), dtype=np.uint8)
        self.age = np.zeros((self.height, self.width), dtype=np.float32)
        self.trail = np.zeros((self.height, self.width), dtype=np.float32)
        self.last_step_frame = -999999
        self.generation = 0
        self.words = word_field.WordField(self.height, self.width)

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
            self.words.resize_if_needed(height, width)
            return True
        return False

    def clear(self):
        self.grid.fill(0)
        self.age.fill(0.0)
        self.trail.fill(0.0)
        self.generation = 0
        self.words.clear_highlights()

    def reshuffle_words(self, word_mode=0):
        if word_mode == 0:
            self.words.build_hidden_field()
            self.words.clear_highlights()
        else:
            self.words.randomize_whisper_letters()

    def fill_random(self, density=config.DEFAULT_SEED_DENSITY):
        prob = float(density) * 0.35
        self.grid = (np.random.random((self.height, self.width)) < prob).astype(np.uint8)
        self.age = self.grid.astype(np.float32) * 0.15
        self.trail = self.grid.astype(np.float32)
        self.generation = 0
        self.words.clear_highlights()

    def seed_from_rgba(self, rgba_array, threshold=config.DEFAULT_THRESHOLD, density=config.DEFAULT_SEED_DENSITY):
        if rgba_array is None or rgba_array.size == 0:
            return

        # Downsample cleanly when input TOP (e.g. 900x1280) is higher-res than cell grid
        in_h, in_w = rgba_array.shape[:2]
        if (in_h, in_w) != (self.height, self.width):
            ys = np.linspace(0, in_h - 1, self.height).astype(np.int32)
            xs = np.linspace(0, in_w - 1, self.width).astype(np.int32)
            rgba_array = rgba_array[np.ix_(ys, xs)]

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
        self.words.clear_highlights()

    def step(
        self,
        decay=config.DEFAULT_DECAY,
        age_growth=config.AGE_GROWTH_RATE,
        enable_words=False,
        word_mode=0,
        hold_steps=config.DEFAULT_WORD_HOLD_STEPS,
        match_ratio=config.DEFAULT_WORD_MATCH_RATIO,
        whisper_bias=config.DEFAULT_WHISPER_BIAS,
        lock_words=config.DEFAULT_LOCK_WORDS,
    ):
        prev_grid = self.grid

        # Exact toroidal 8-neighbor count (matches C++ Simulation::CountLiveNeighbours)
        neighbors = (
            np.roll(np.roll(prev_grid, -1, axis=0), -1, axis=1) +
            np.roll(prev_grid, -1, axis=0) +
            np.roll(np.roll(prev_grid, -1, axis=0),  1, axis=1) +
            np.roll(prev_grid, -1, axis=1) +
            np.roll(prev_grid,  1, axis=1) +
            np.roll(np.roll(prev_grid,  1, axis=0), -1, axis=1) +
            np.roll(prev_grid,  1, axis=0) +
            np.roll(np.roll(prev_grid,  1, axis=0),  1, axis=1)
        )

        born = (prev_grid == 0) & (neighbors == 3)
        survive = (prev_grid == 1) & ((neighbors == 2) | (neighbors == 3))
        new_grid = (born | survive).astype(np.uint8)

        if enable_words:
            if lock_words:
                new_grid = self.words.apply_locks(new_grid)
            self.words.update(
                prev_grid=prev_grid,
                new_grid=new_grid,
                mode=word_mode,
                hold_steps=hold_steps,
                match_ratio=match_ratio,
                whisper_bias=whisper_bias,
                lock_words=lock_words,
            )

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
            self.words.highlight_timer[y0:y1, x0:x1][circle] = 0
            self.words.lock_timer[y0:y1, x0:x1][circle] = 0
