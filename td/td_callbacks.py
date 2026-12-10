"""
TouchDesigner Script TOP entry point for Conway's Game of Life.

Setup in TouchDesigner (one-time):
1. Point your `script1_callbacks` DAT -> `File` parameter to this file:
   .../Conway-s-Game-of-Life-project/td/td_callbacks.py
   and enable `Sync to File`.
2. Select `script1` (Script TOP) -> click `Setup` under `Setup Parameters`.
3. Whenever you edit `config.py`, `engine.py`, `word_field.py`, or `renderer.py`,
   click `Reload Modules` in the `GameOfLife` tab — no need to re-import!
"""

import importlib
import os
import sys


def _resolve_td_dir():
    try:
        file_path = me.par.file.eval()  # noqa: F821 (TouchDesigner builtin)
        if file_path:
            if not os.path.isabs(file_path):
                file_path = os.path.join(project.folder, file_path)  # noqa: F821
            return os.path.dirname(os.path.abspath(file_path))
    except Exception:
        pass
    try:
        return os.path.dirname(os.path.abspath(__file__))
    except Exception:
        return os.getcwd()


_TD_DIR = _resolve_td_dir()
if _TD_DIR and _TD_DIR not in sys.path:
    sys.path.insert(0, _TD_DIR)

import config
import word_field
import engine
import renderer

# Per-operator simulation instances kept in RAM for fast 60 FPS cooking
_ENGINES = {}


def _par(scriptOp, name, default):
    p = getattr(scriptOp.par, name, None)
    return p.eval() if p is not None else default


def _rgb(scriptOp, base_name, default):
    return (
        float(_par(scriptOp, base_name + 'r', default[0])),
        float(_par(scriptOp, base_name + 'g', default[1])),
        float(_par(scriptOp, base_name + 'b', default[2])),
    )


def _set_rgb_defaults(pars, rgb_tuple):
    for p, val in zip(pars, rgb_tuple):
        p.default = val
        p.val = val


def _target_resolution(scriptOp):
    cell_size = max(1, int(_par(scriptOp, 'Cellsize', config.DEFAULT_CELL_SIZE)))
    if len(scriptOp.inputs) > 0 and scriptOp.inputs[0] is not None:
        in_h = scriptOp.inputs[0].height
        in_w = scriptOp.inputs[0].width
    else:
        in_h = config.DEFAULT_HEIGHT
        in_w = config.DEFAULT_WIDTH

    # Same formula as C++ Grid::Grid(width, height, cellSize)
    rows = max(4, in_h // cell_size)
    cols = max(4, in_w // cell_size)
    return rows, cols


def _get_engine(scriptOp):
    h, w = _target_resolution(scriptOp)
    key = scriptOp.path
    eng = _ENGINES.get(key)
    resized = False
    if eng is None:
        eng = engine.GameOfLifeEngine(height=h, width=w)
        _ENGINES[key] = eng
        resized = True
    else:
        resized = eng.resize_if_needed(h, w)

    # Auto-reseed smoothly whenever Cell Size changes so you see live feedback
    if resized and len(scriptOp.inputs) > 0 and scriptOp.inputs[0] is not None:
        arr = scriptOp.inputs[0].numpyArray(delayed=False)
        eng.seed_from_rgba(
            arr,
            threshold=_par(scriptOp, 'Threshold', config.DEFAULT_THRESHOLD),
            density=_par(scriptOp, 'Seeddensity', config.DEFAULT_SEED_DENSITY),
        )
    return eng


def _reload_modules():
    importlib.reload(config)
    importlib.reload(word_field)
    importlib.reload(engine)
    importlib.reload(renderer)

    # Upgrade live instances cleanly while keeping current cell grids intact
    for key, old_eng in list(_ENGINES.items()):
        new_eng = engine.GameOfLifeEngine(height=old_eng.height, width=old_eng.width)
        new_eng.grid = old_eng.grid.copy()
        new_eng.age = old_eng.age.copy()
        new_eng.trail = old_eng.trail.copy()
        new_eng.last_step_frame = old_eng.last_step_frame
        new_eng.generation = old_eng.generation
        _ENGINES[key] = new_eng


def _word_mode_int(scriptOp):
    val = str(_par(scriptOp, 'Wordmode', config.DEFAULT_WORD_MODE)).lower()
    return 1 if val == 'whisper' else 0


def _is_ascii_mode(scriptOp):
    val = str(_par(scriptOp, 'Outputmode', config.DEFAULT_OUTPUT_MODE)).lower()
    return val == 'ascii'


def onSetupParameters(scriptOp):
    # Always reload submodules on Setup so newly added config constants exist immediately
    _reload_modules()
    page = scriptOp.appendCustomPage('GameOfLife')

    page.appendPulse('Seed', label='Seed From Input')
    page.appendPulse('Random', label='Fill Random')
    page.appendPulse('Clear', label='Clear Grid')
    page.appendPulse('Step', label='Single Step')
    page.appendPulse('Reload', label='Reload Modules')

    p = page.appendToggle('Run', label='Run Simulation')[0]
    p.default = config.DEFAULT_RUN
    p.val = config.DEFAULT_RUN

    p = page.appendInt('Cellsize', label='Cell Size (px)')[0]
    p.default = config.DEFAULT_CELL_SIZE
    p.val = config.DEFAULT_CELL_SIZE
    p.min = 2
    p.max = 128
    p.normMin = 2
    p.normMax = 96
    p.clampMin = True

    p = page.appendInt('Stepframes', label='Step Every N Frames')[0]
    p.default = config.DEFAULT_STEP_FRAMES
    p.val = config.DEFAULT_STEP_FRAMES
    p.min = 1
    p.max = 30
    p.normMin = 1
    p.normMax = 15
    p.clampMin = True

    p = page.appendFloat('Threshold', label='Input Threshold')[0]
    p.default = config.DEFAULT_THRESHOLD
    p.val = config.DEFAULT_THRESHOLD
    p.min = 0.01
    p.max = 0.99
    p.normMin = 0.01
    p.normMax = 0.99

    p = page.appendFloat('Seeddensity', label='Seed Density')[0]
    p.default = config.DEFAULT_SEED_DENSITY
    p.val = config.DEFAULT_SEED_DENSITY
    p.min = 0.05
    p.max = 1.0
    p.normMin = 0.05
    p.normMax = 1.0

    p = page.appendFloat('Decay', label='Trail Decay')[0]
    p.default = config.DEFAULT_DECAY
    p.val = config.DEFAULT_DECAY
    p.min = 0.0
    p.max = 0.99
    p.normMin = 0.0
    p.normMax = 0.99

    # --- Output & Typography / Word-Emergence controls ---
    p = page.appendMenu('Outputmode', label='Output Mode')[0]
    p.menuNames = ['pixels', 'ascii']
    p.menuLabels = ['Pixels (Direct)', 'ASCII Data (for GLSL)']
    p.default = config.DEFAULT_OUTPUT_MODE
    p.val = config.DEFAULT_OUTPUT_MODE
    p.startSection = True

    p = page.appendMenu('Wordmode', label='Word Emergence Mode')[0]
    p.menuNames = ['hidden', 'whisper']
    p.menuLabels = ['Hidden Word Field', 'Whispering Letters']
    p.default = config.DEFAULT_WORD_MODE
    p.val = config.DEFAULT_WORD_MODE

    page.appendPulse('Reshuffle', label='Reshuffle Words')

    p = page.appendInt('Wordhold', label='Word Highlight Steps')[0]
    p.default = config.DEFAULT_WORD_HOLD_STEPS
    p.val = config.DEFAULT_WORD_HOLD_STEPS
    p.min = 2
    p.max = 90
    p.normMin = 5
    p.normMax = 45
    p.clampMin = True

    p = page.appendFloat('Wordmatch', label='Word Match Ratio')[0]
    p.default = config.DEFAULT_WORD_MATCH_RATIO
    p.val = config.DEFAULT_WORD_MATCH_RATIO
    p.min = 0.50
    p.max = 1.00
    p.normMin = 0.60
    p.normMax = 1.00

    p = page.appendFloat('Whisperbias', label='Whisper Bias')[0]
    p.default = config.DEFAULT_WHISPER_BIAS
    p.val = config.DEFAULT_WHISPER_BIAS
    p.min = 0.0
    p.max = 1.0
    p.normMin = 0.0
    p.normMax = 1.0

    p = page.appendToggle('Lockwords', label='Briefly Lock Found Words')[0]
    p.default = config.DEFAULT_LOCK_WORDS
    p.val = config.DEFAULT_LOCK_WORDS

    # --- Pixel Mode Colours ---
    p = page.appendToggle('Colormode', label='Built-in Chromatic Mode')[0]
    p.default = config.DEFAULT_COLOR_MODE
    p.val = config.DEFAULT_COLOR_MODE
    p.startSection = True

    _set_rgb_defaults(page.appendRGB('Bgcolor', label='Background Color'), config.DEFAULT_BG_COLOR)
    _set_rgb_defaults(page.appendRGB('Birthcolor', label='Birth Color'), config.DEFAULT_BIRTH_COLOR)
    _set_rgb_defaults(page.appendRGB('Corecolor', label='Stable Core Color'), config.DEFAULT_CORE_COLOR)
    _set_rgb_defaults(page.appendRGB('Trailcolor', label='Trail Color'), config.DEFAULT_TRAIL_COLOR)

    # --- Interactive Brush ---
    p = page.appendFloat('Mousex', label='Brush X (0-1)')[0]
    p.default = 0.5
    p.val = 0.5
    p.startSection = True
    p = page.appendFloat('Mousey', label='Brush Y (0-1)')[0]
    p.default = 0.5
    p.val = 0.5
    p = page.appendToggle('Draw', label='Brush Draw')[0]
    p.default = False
    p.val = False
    p = page.appendToggle('Erase', label='Brush Erase')[0]
    p.default = False
    p.val = False
    p = page.appendInt('Brushsize', label='Brush Radius')[0]
    p.default = config.DEFAULT_BRUSH_SIZE
    p.val = config.DEFAULT_BRUSH_SIZE
    p.min = 1
    p.max = 30
    p.normMin = 1
    p.normMax = 20
    return


def _run_step(scriptOp, eng):
    eng.step(
        decay=_par(scriptOp, 'Decay', config.DEFAULT_DECAY),
        enable_words=_is_ascii_mode(scriptOp),
        word_mode=_word_mode_int(scriptOp),
        hold_steps=int(_par(scriptOp, 'Wordhold', config.DEFAULT_WORD_HOLD_STEPS)),
        match_ratio=float(_par(scriptOp, 'Wordmatch', config.DEFAULT_WORD_MATCH_RATIO)),
        whisper_bias=float(_par(scriptOp, 'Whisperbias', config.DEFAULT_WHISPER_BIAS)),
        lock_words=bool(_par(scriptOp, 'Lockwords', config.DEFAULT_LOCK_WORDS)),
    )


def onPulse(par):
    scriptOp = par.owner

    if par.name == 'Reload':
        _reload_modules()
        return

    eng = _get_engine(scriptOp)

    if par.name == 'Seed':
        if len(scriptOp.inputs) > 0 and scriptOp.inputs[0] is not None:
            arr = scriptOp.inputs[0].numpyArray(delayed=False)
            eng.seed_from_rgba(
                arr,
                threshold=_par(scriptOp, 'Threshold', config.DEFAULT_THRESHOLD),
                density=_par(scriptOp, 'Seeddensity', config.DEFAULT_SEED_DENSITY),
            )
    elif par.name == 'Random':
        eng.fill_random(density=_par(scriptOp, 'Seeddensity', config.DEFAULT_SEED_DENSITY))
    elif par.name == 'Clear':
        eng.clear()
    elif par.name == 'Reshuffle':
        eng.reshuffle_words(word_mode=_word_mode_int(scriptOp))
    elif par.name == 'Step':
        _run_step(scriptOp, eng)
    return


def onCook(scriptOp):
    frame = int(absTime.frame)  # noqa: F821 (TouchDesigner builtin)

    eng = _get_engine(scriptOp)

    eng.apply_brush(
        u=_par(scriptOp, 'Mousex', 0.5),
        v=_par(scriptOp, 'Mousey', 0.5),
        radius=_par(scriptOp, 'Brushsize', config.DEFAULT_BRUSH_SIZE),
        draw=bool(_par(scriptOp, 'Draw', False)),
        erase=bool(_par(scriptOp, 'Erase', False)),
    )

    step_every = max(1, int(_par(scriptOp, 'Stepframes', config.DEFAULT_STEP_FRAMES)))

    if bool(_par(scriptOp, 'Run', config.DEFAULT_RUN)):
        if frame - eng.last_step_frame >= step_every or frame < eng.last_step_frame:
            _run_step(scriptOp, eng)
            eng.last_step_frame = frame

    if _is_ascii_mode(scriptOp):
        rgba = renderer.render_ascii_data(eng)
    else:
        rgba = renderer.render_rgba(
            eng,
            chromatic=bool(_par(scriptOp, 'Colormode', config.DEFAULT_COLOR_MODE)),
            bg_color=_rgb(scriptOp, 'Bgcolor', config.DEFAULT_BG_COLOR),
            birth_color=_rgb(scriptOp, 'Birthcolor', config.DEFAULT_BIRTH_COLOR),
            core_color=_rgb(scriptOp, 'Corecolor', config.DEFAULT_CORE_COLOR),
            trail_color=_rgb(scriptOp, 'Trailcolor', config.DEFAULT_TRAIL_COLOR),
        )

    scriptOp.copyNumpyArray(rgba)
    return
