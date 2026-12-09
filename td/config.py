"""
Configuration constants, defaults, and starter palettes for the
TouchDesigner Conway's Game of Life implementation.
"""

# Default grid resolution when no input TOP is connected (matches C++ 1280x720 / cellSize 8)
DEFAULT_WIDTH = 160
DEFAULT_HEIGHT = 90

# Simulation defaults
DEFAULT_RUN = True
DEFAULT_STEP_FRAMES = 3
DEFAULT_THRESHOLD = 0.35
DEFAULT_SEED_DENSITY = 0.70
DEFAULT_DECAY = 0.92
AGE_GROWTH_RATE = 0.06

# Interactive brush defaults
DEFAULT_BRUSH_SIZE = 4
BRUSH_DRAW_DENSITY = 0.75

# Visual defaults
DEFAULT_COLOR_MODE = True
DEFAULT_BG_COLOR = (0.04, 0.05, 0.08)       # Deep charcoal
DEFAULT_BIRTH_COLOR = (0.98, 0.18, 0.55)    # Acid magenta (change live in TD!)
DEFAULT_CORE_COLOR = (1.00, 0.88, 0.25)     # Warm gold
DEFAULT_TRAIL_COLOR = (0.16, 0.36, 0.95)    # Electric cobalt

# Starter semantic word -> RGB (0..1) palette for upcoming ASCII / word-emergence mode
WORD_PALETTE = {
    "ALIVE":  (0.20, 0.95, 0.45),  # Electric lime
    "DECAY":  (0.95, 0.42, 0.12),  # Burnt amber / rust
    "CHAOS":  (0.98, 0.12, 0.58),  # Acid magenta
    "ORDER":  (0.15, 0.45, 0.98),  # Cobalt blue
    "LIGHT":  (1.00, 0.88, 0.25),  # Warm gold
    "VOID":   (0.48, 0.18, 0.85),  # Deep violet
    "FORM":   (0.10, 0.88, 0.90),  # Cyan
    "PULSE":  (1.00, 0.25, 0.32),  # Vermilion coral
    "ECHO":   (0.75, 0.82, 1.00),  # Ice silver-blue
    "GROW":   (0.45, 0.98, 0.22),  # Leaf neon
}
