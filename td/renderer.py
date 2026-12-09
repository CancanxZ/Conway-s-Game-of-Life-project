"""
Visual packing / colour rendering for TouchDesigner Script TOP output.
Separates visual representation (chromatic palette, grayscale Lookup, future ASCII data)
from the Game of Life simulation logic in engine.py.
"""

import numpy as np
import config


def render_rgba(
    engine,
    chromatic=True,
    bg_color=config.DEFAULT_BG_COLOR,
    birth_color=config.DEFAULT_BIRTH_COLOR,
    core_color=config.DEFAULT_CORE_COLOR,
    trail_color=config.DEFAULT_TRAIL_COLOR,
):
    """
    Converts GameOfLifeEngine state into a contiguous (H, W, 4) float32 RGBA array
    ready for TouchDesigner's scriptOp.copyNumpyArray().
    """
    h, w = engine.height, engine.width
    alive = engine.grid.astype(np.float32)
    age = engine.age
    trail = engine.trail

    out = np.empty((h, w, 4), dtype=np.float32)

    if chromatic:
        bg = np.array(bg_color, dtype=np.float32).reshape(1, 1, 3)
        birth = np.array(birth_color, dtype=np.float32).reshape(1, 1, 3)
        core = np.array(core_color, dtype=np.float32).reshape(1, 1, 3)
        trail_col = np.array(trail_color, dtype=np.float32).reshape(1, 1, 3)

        # Interpolate live cells from birth_color (young) -> core_color (mature)
        age_t = np.clip(age, 0.0, 1.0)[..., None]
        live_rgb = birth * (1.0 - age_t) + core * age_t

        # Layer smoothly: background -> fading trail -> live cell (works on dark & light paper BGs!)
        trail_t = np.clip(trail, 0.0, 1.0)[..., None]
        alive_t = alive[..., None]

        rgb = bg * (1.0 - trail_t) + trail_col * trail_t
        rgb = rgb * (1.0 - alive_t) + live_rgb * alive_t

        out[:, :, :3] = np.clip(rgb, 0.0, 1.0)
        out[:, :, 3] = 1.0
    else:
        # Clean lifecycle grayscale (ideal for feeding directly into Lookup TOP + Ramp TOP)
        val = np.clip(trail * 0.60 + alive * 0.25 + age * 0.30, 0.0, 1.0)
        out[:, :, 0] = val
        out[:, :, 1] = val
        out[:, :, 2] = val
        out[:, :, 3] = 1.0

    return np.ascontiguousarray(out)
