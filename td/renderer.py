"""
Visual packing / colour rendering for TouchDesigner Script TOP output.

Supports two output pipelines:
  1. render_rgba(...)       — Direct coloured pixel grid (or grayscale for Lookup TOP).
  2. render_ascii_data(...) — Encodes glyph index, lifecycle/word-highlight energy,
                              and semantic colour ID into RGBA for td/shaders/ascii_gol.frag.
"""

import numpy as np
import config
import word_field


def render_rgba(
    engine,
    chromatic=True,
    bg_color=config.DEFAULT_BG_COLOR,
    birth_color=config.DEFAULT_BIRTH_COLOR,
    core_color=config.DEFAULT_CORE_COLOR,
    trail_color=config.DEFAULT_TRAIL_COLOR,
):
    """Direct visual pixel output (H, W, 4) float32 RGBA."""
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

        age_t = np.clip(age, 0.0, 1.0)[..., None]
        live_rgb = birth * (1.0 - age_t) + core * age_t

        trail_t = np.clip(trail, 0.0, 1.0)[..., None]
        alive_t = alive[..., None]

        rgb = bg * (1.0 - trail_t) + trail_col * trail_t
        rgb = rgb * (1.0 - alive_t) + live_rgb * alive_t

        out[:, :, :3] = np.clip(rgb, 0.0, 1.0)
        out[:, :, 3] = 1.0
    else:
        val = np.clip(trail * 0.60 + alive * 0.25 + age * 0.30, 0.0, 1.0)
        out[:, :, 0] = val
        out[:, :, 1] = val
        out[:, :, 2] = val
        out[:, :, 3] = 1.0

    return np.ascontiguousarray(out)


def render_ascii_data(engine):
    """
    Packs ASCII / Word-Emergence state into an RGBA float32 texture for td/shaders/ascii_gol.frag:
      R = (glyph_idx + 0.5) / 32.0   (0 = empty, 1..26 = A..Z, 27..31 = . + : - /)
      G = energy:
            0.00          = dead
            0.01 .. 0.55  = normal trail / alive cell
            0.60 .. 1.00  = discovered word highlight envelope
      B = meta:
            when G < 0.58 : cell age (0..1)
            when G >= 0.58: (word_color_idx + 0.5) / 12.0
      A = 1.0 (always opaque so TouchDesigner never premultiplies data away)
    """
    h, w = engine.height, engine.width
    alive = engine.grid == 1
    trail = engine.trail
    age = engine.age
    wf = engine.words

    hl_active = wf.highlight_timer > 0
    hl_norm = np.where(
        hl_active,
        wf.highlight_timer.astype(np.float32) / np.maximum(wf.highlight_max.astype(np.float32), 1.0),
        0.0,
    )

    # Glyph selection:
    # - Highlighted word OR alive cell -> actual letter (A-Z)
    # - Fading dead trail -> dissolves through subtle typographic symbols (+ : - .)
    glyph = np.zeros((h, w), dtype=np.uint8)
    glyph[trail > 0.08] = word_field.GLYPH_DOT
    glyph[trail > 0.20] = word_field.GLYPH_DASH
    glyph[trail > 0.36] = word_field.GLYPH_COLON
    glyph[trail > 0.58] = word_field.GLYPH_PLUS
    show_letter = alive | hl_active
    glyph[show_letter] = wf.letters[show_letter]

    # Energy channel (G)
    normal_energy = np.clip(trail * 0.30 + alive.astype(np.float32) * 0.25, 0.0, 0.55)
    energy = np.where(hl_active, 0.60 + 0.40 * hl_norm, normal_energy)

    # Meta channel (B)
    color_encoded = (wf.word_color_id.astype(np.float32) + 0.5) / 12.0
    meta = np.where(hl_active, color_encoded, np.clip(age, 0.0, 1.0))

    out = np.empty((h, w, 4), dtype=np.float32)
    out[:, :, 0] = (glyph.astype(np.float32) + 0.5) / 32.0
    out[:, :, 1] = energy.astype(np.float32)
    out[:, :, 2] = meta.astype(np.float32)
    out[:, :, 3] = 1.0

    return np.ascontiguousarray(out)
