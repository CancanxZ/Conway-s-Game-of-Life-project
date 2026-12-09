"""
Visual packing / colour rendering for TouchDesigner Script TOP output.
Separates visual representation (chromatic, grayscale Lookup, future ASCII data)
from the Game of Life simulation logic in engine.py.
"""

import numpy as np


def render_rgba(engine, chromatic=True):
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
        # Lifecycle colour mapping:
        # Birth = magenta/coral, Stable Core = warm gold/white, Dying Trail = deep indigo/blue
        out[:, :, 0] = np.clip(alive * 0.95 + trail * 0.35, 0.0, 1.0)
        out[:, :, 1] = np.clip(age * 0.95 + trail * 0.20, 0.0, 1.0)
        out[:, :, 2] = np.clip(trail * 0.95 + (alive * (1.0 - age)) * 0.60, 0.0, 1.0)
        out[:, :, 3] = 1.0
    else:
        # Clean lifecycle grayscale (ideal for feeding directly into Lookup TOP + Ramp TOP)
        val = np.clip(trail * 0.60 + alive * 0.25 + age * 0.30, 0.0, 1.0)
        out[:, :, 0] = val
        out[:, :, 1] = val
        out[:, :, 2] = val
        out[:, :, 3] = 1.0

    return np.ascontiguousarray(out)
