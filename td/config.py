"""
Configuration constants, defaults, and semantic word palettes for the
TouchDesigner Conway's Game of Life implementation.
"""

# Default grid resolution & cell size (matches C++ Grid(width, height, cellSize))
DEFAULT_WIDTH = 900
DEFAULT_HEIGHT = 1280
DEFAULT_CELL_SIZE = 32                      # Slide live in TD: bigger = bigger letters/cells!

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

# Pixel mode visual defaults
DEFAULT_COLOR_MODE = True
DEFAULT_BG_COLOR = (0.04, 0.05, 0.08)       # Deep charcoal
DEFAULT_BIRTH_COLOR = (0.98, 0.18, 0.55)    # Acid magenta
DEFAULT_CORE_COLOR = (1.00, 0.88, 0.25)     # Warm gold
DEFAULT_TRAIL_COLOR = (0.16, 0.36, 0.95)    # Electric cobalt

# ASCII / Word-Emergence defaults
DEFAULT_OUTPUT_MODE = 'pixels'              # 'pixels' (for simple_letters.frag) or 'ascii'
DEFAULT_WORD_MODE = 'hidden'                # 'hidden' (Method A) or 'whisper' (Method B)
DEFAULT_WORD_HOLD_STEPS = 20
DEFAULT_WORD_MATCH_RATIO = 0.85
DEFAULT_WHISPER_BIAS = 0.86
DEFAULT_LOCK_WORDS = True

# 12 semantic words & RGB (0..1) colours — order matches td/shaders/ascii_gol.frag 1:1
# Edit these words anytime and click "Reload Modules" + "Reshuffle Words" in TD!
WORD_PALETTE = {
    "ALIVE":  (0.22, 0.96, 0.45),  # 0  - Electric lime
    "CHAOS":  (0.98, 0.12, 0.58),  # 1  - Acid magenta
    "ORDER":  (0.15, 0.48, 1.00),  # 2  - Cobalt blue
    "DECAY":  (0.98, 0.36, 0.12),  # 3  - Burnt vermilion
    "LIGHT":  (1.00, 0.86, 0.20),  # 4  - Warm gold
    "VOID":   (0.58, 0.22, 1.00),  # 5  - Deep violet
    "FORM":   (0.08, 0.90, 0.94),  # 6  - Electric cyan
    "TYPE":   (1.00, 0.26, 0.38),  # 7  - Hot coral
    "COLOR":  (1.00, 0.62, 0.08),  # 8  - Solar orange
    "ECHO":   (0.55, 0.72, 1.00),  # 9  - Ice periwinkle
    "GROW":   (0.65, 1.00, 0.15),  # 10 - Acid chartreuse
    "MIND":   (0.94, 0.35, 0.92),  # 11 - Orchid pink
}
