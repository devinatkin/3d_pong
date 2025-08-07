from enum import Enum, auto
import pyglet
from . import settings as S
from .ui import TextBatch

class MenuState(Enum):
    MAIN = auto()
    SETTINGS = auto()
    CONTROLS = auto()

class Menu:
    def __init__(self, window):
        self.window = window
        self.state = MenuState.MAIN
        self.selected = 0
        self.options_main = ["Start Game", "Settings", "Controls", "Quit"]
        self.options_settings = [
            f"Points to win: {S.POINTS_TO_WIN}",
            f"AI difficulty (speed): {S.AI_MAX_SPEED:.1f}",
            f"Capture mouse on play: {'On' if S.CAPTURE_MOUSE_ON_PLAY else 'Off'}",
            "Back"
        ]
        self.options_controls = [
            "W/S/A/D - Move paddle",
            "Mouse - Move paddle (hold left button to capture)",
            "P - Pause / Resume",
            "Esc - Back / Pause",
            "Back"
        ]

    def on_key_press(self, symbol):
        if self.state == MenuState.MAIN:
            if symbol in (pyglet.window.key.UP, pyglet.window.key.W):
                self.selected = max(0, self.selected - 1)
            elif symbol in (pyglet.window.key.DOWN, pyglet.window.key.S):
                self.selected = min(len(self.options_main)-1, self.selected + 1)
            elif symbol in (pyglet.window.key.ENTER, pyglet.window.key.SPACE):
                return self.activate_main()
        elif self.state == MenuState.SETTINGS:
            if symbol in (pyglet.window.key.UP, pyglet.window.key.W):
                self.selected = max(0, self.selected - 1)
            elif symbol in (pyglet.window.key.DOWN, pyglet.window.key.S):
                self.selected = min(len(self.options_settings)-1, self.selected + 1)
            elif symbol in (pyglet.window.key.LEFT, pyglet.window.key.A):
                self.adjust_setting(-1)
            elif symbol in (pyglet.window.key.RIGHT, pyglet.window.key.D):
                self.adjust_setting(+1)
            elif symbol in (pyglet.window.key.ENTER, pyglet.window.key.SPACE, pyglet.window.key.ESCAPE):
                if self.selected == len(self.options_settings)-1:
                    self.state = MenuState.MAIN
                    self.selected = 0
        elif self.state == MenuState.CONTROLS:
            if symbol in (pyglet.window.key.ENTER, pyglet.window.key.SPACE, pyglet.window.key.ESCAPE):
                self.state = MenuState.MAIN
                self.selected = 0

    def activate_main(self):
        opt = self.options_main[self.selected]
        if opt == "Start Game":
            return "start"
        elif opt == "Settings":
            self.state = MenuState.SETTINGS
            self.selected = 0
        elif opt == "Controls":
            self.state = MenuState.CONTROLS
            self.selected = 0
        elif opt == "Quit":
            return "quit"

    def adjust_setting(self, delta):
        import importlib
        from . import settings as S_mod
        if self.selected == 0:  # points to win
            S_mod.POINTS_TO_WIN = max(1, S_mod.POINTS_TO_WIN + delta)
        elif self.selected == 1:  # AI speed
            S_mod.AI_MAX_SPEED = max(5.0, min(80.0, S_mod.AI_MAX_SPEED + delta*1.0))
        elif self.selected == 2:  # capture mouse
            S_mod.CAPTURE_MOUSE_ON_PLAY = not S_mod.CAPTURE_MOUSE_ON_PLAY
        self.refresh_settings_labels()

    def refresh_settings_labels(self):
        from . import settings as S_mod
        self.options_settings = [
            f"Points to win: {S_mod.POINTS_TO_WIN}",
            f"AI difficulty (speed): {S_mod.AI_MAX_SPEED:.1f}",
            f"Capture mouse on play: {'On' if S_mod.CAPTURE_MOUSE_ON_PLAY else 'Off'}",
            "Back"
        ]

    def draw(self):
        batch = TextBatch()
        cx = self.window.width//2
        cy = int(self.window.height*0.62)
        title = batch.add_label("3D PONG", cx, self.window.height-120, font_size=56)
        if self.state == MenuState.MAIN:
            for i, text in enumerate(self.options_main):
                color = S.COLOR_HILITE if i == self.selected else S.COLOR_TEXT
                batch.add_label(text, cx, cy - i*48, font_size=28, color=color)
        elif self.state == MenuState.SETTINGS:
            batch.add_label("Settings", cx, cy + 20, font_size=36)
            for i, text in enumerate(self.options_settings):
                color = S.COLOR_HILITE if i == self.selected else S.COLOR_TEXT
                batch.add_label(text, cx, cy - 40 - i*36, font_size=22, color=color)
            batch.add_label("←/→ to adjust", cx, cy - 40 - len(self.options_settings)*36, font_size=16)
        elif self.state == MenuState.CONTROLS:
            batch.add_label("Controls", cx, cy + 20, font_size=36)
            for i, text in enumerate(self.options_controls):
                batch.add_label(text, cx, cy - 40 - i*32, font_size=20)
        batch.draw()
