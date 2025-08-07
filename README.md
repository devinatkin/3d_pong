# 3D Pong (pyglet)

A lightweight 3D Pong written in Python using `pyglet`'s built-in OpenGL.

## Features
- 3D gameplay: paddles are planes, ball is a cube
- Polished UI: start menu, pause menu, game over screen
- Scoring and race-to target
- Single-player vs AI (difficulty adjustable)
- Keyboard or mouse controls
- Configurable options in `game/settings.py`

## Requirements
- Python 3.8+
- `pyglet` (installed automatically if you run `pip install -r requirements.txt`)

## Quick Start
```bash
pip install -r requirements.txt
python main.py
```
- Use the menu to Start Game, tweak Settings, or Quit.
- During gameplay:
  - Mouse moves your paddle (hold mouse left button to capture, or enable auto-capture in settings).
  - Keyboard: W/S move up/down; A/D move left/right.
  - `P` to pause, `Esc` to back or open the pause menu.
  - `R` to restart the round after a score.
- First to the target score (default 7) wins.

## Notes
- If performance stutters, reduce `WINDOW_WIDTH/HEIGHT` and/or `DRAW_FLOOR_GRID` in `settings.py`.
- Tested on macOS and Linux. Windows should work too.
