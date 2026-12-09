"""
TouchDesigner Script TOP entry point for Conway's Game of Life.

Setup in TouchDesigner (one-time):
1. Point your `script1_callbacks` DAT -> `File` parameter to this file:
   .../Conway-s-Game-of-Life-project/td/td_callbacks.py
   and enable `Sync to File` (or click `Load File`).
2. Select `script1` (Script TOP) -> click `Setup` under `Setup Parameters`.
3. Whenever you edit `config.py`, `engine.py`, or `renderer.py`, just click
   `Reload Modules` in the `GameOfLife` tab — no need to re-import!
"""

import importlib
import os
import sys


def _resolve_td_dir():
    # TouchDesigner provides `me` pointing to this callbacks DAT
    try:
        file_path = me.par.file.eval()  # noqa: F821 (TouchDesigner builtin)
        if file_path:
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
    if len(scriptOp.inputs) > 0 and scriptOp.inputs[0] is not None:
        return scriptOp.inputs[0].height, scriptOp.inputs[0].width
    return config.DEFAULT_HEIGHT, config.DEFAULT_WIDTH


def _get_engine(scriptOp):
    h, w = _target_resolution(scriptOp)
    key = scriptOp.path
    eng = _ENGINES.get(key)
    if eng is None:
        eng = engine.GameOfLifeEngine(height=h, width=w)
        _ENGINES[key] = eng
    else:
        eng.resize_if_needed(h, w)
    return eng


def _reload_modules():
    importlib.reload(config)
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


def onSetupParameters(scriptOp):
    page = scriptOp.appendCustomPage('GameOfLife')

    page.appendPulse('Seed', label='Seed From Input')
    page.appendPulse('Random', label='Fill Random')
    page.appendPulse('Clear', label='Clear Grid')
    page.appendPulse('Step', label='Single Step')
    page.appendPulse('Reload', label='Reload Modules')

    p = page.appendToggle('Run', label='Run Simulation')[0]
    p.default = config.DEFAULT_RUN
    p.val = config.DEFAULT_RUN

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

    p = page.appendToggle('Colormode', label='Built-in Chromatic Mode')[0]
    p.default = config.DEFAULT_COLOR_MODE
    p.val = config.DEFAULT_COLOR_MODE

    _set_rgb_defaults(page.appendRGB('Bgcolor', label='Background Color'), config.DEFAULT_BG_COLOR)
    _set_rgb_defaults(page.appendRGB('Birthcolor', label='Birth Color'), config.DEFAULT_BIRTH_COLOR)
    _set_rgb_defaults(page.appendRGB('Corecolor', label='Stable Core Color'), config.DEFAULT_CORE_COLOR)
    _set_rgb_defaults(page.appendRGB('Trailcolor', label='Trail Color'), config.DEFAULT_TRAIL_COLOR)

    # Interactive brush (wire Panel CHOP u/v/lselect/rselect here)
    p = page.appendFloat('Mousex', label='Brush X (0-1)')[0]
    p.default = 0.5
    p.val = 0.5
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
    elif par.name == 'Step':
        eng.step(decay=_par(scriptOp, 'Decay', config.DEFAULT_DECAY))
    return


def onCook(scriptOp):
    # Register frame dependency so TouchDesigner updates live every frame
    frame = int(absTime.frame)  # noqa: F821 (TouchDesigner builtin)

    eng = _get_engine(scriptOp)

    # Apply interactive brush if active
    eng.apply_brush(
        u=_par(scriptOp, 'Mousex', 0.5),
        v=_par(scriptOp, 'Mousey', 0.5),
        radius=_par(scriptOp, 'Brushsize', config.DEFAULT_BRUSH_SIZE),
        draw=bool(_par(scriptOp, 'Draw', False)),
        erase=bool(_par(scriptOp, 'Erase', False)),
    )

    # Advance simulation every N frames when Run is enabled
    step_every = max(1, int(_par(scriptOp, 'Stepframes', config.DEFAULT_STEP_FRAMES)))
    decay = float(_par(scriptOp, 'Decay', config.DEFAULT_DECAY))

    if bool(_par(scriptOp, 'Run', config.DEFAULT_RUN)):
        if frame - eng.last_step_frame >= step_every or frame < eng.last_step_frame:
            eng.step(decay=decay)
            eng.last_step_frame = frame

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
