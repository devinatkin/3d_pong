import time
import math
import random
from enum import Enum, auto
from typing import Optional

import pyglet
from pyglet import gl

from . import settings as S
from .objects import Paddle, Ball, clamp
from .ui import set_2d, set_3d, clear_color, draw_cube, draw_paddle, draw_floor_grid, TextBatch
from .menu import Menu

class GameMode(Enum):
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    ROUND_OVER = auto()
    GAME_OVER = auto()

class GameApp(pyglet.window.Window):
    def __init__(self):
        config = pyglet.gl.Config(double_buffer=True, sample_buffers=1, samples=4)
        super().__init__(width=S.WINDOW_WIDTH, height=S.WINDOW_HEIGHT,
                         caption=S.WINDOW_CAPTION, resizable=True,
                         fullscreen=S.FULLSCREEN, vsync=S.VSYNC, config=config)
        self.set_minimum_size(800, 450)
        self.mode = GameMode.MENU
        self.menu = Menu(self)
        self.keys = pyglet.window.key.KeyStateHandler()
        self.push_handlers(self.keys)

        # Camera
        self.eye = (0.0, 0.0, 0.0)
        self.center = (0.0, 0.0, -30.0)

        # World
        self.player = Paddle(0.0, 0.0, S.COURT_DEPTH_NEAR, color=S.COLOR_PADDLE_PLAYER)
        self.ai = Paddle(0.0, 0.0, S.COURT_DEPTH_FAR, color=S.COLOR_PADDLE_AI)
        self.ball = Ball(0.0, 0.0, -30.0, 0, 0, -1)
        self.ball.reset(toward_player=False)

        self.player_score = 0
        self.ai_score = 0
        self.last_score_time = 0.0
        self.round_over = False
        self.winner_text = ""

        # AI state
        self.ai_last_update = 0.0
        self.ai_target_x = 0.0
        self.ai_target_y = 0.0

        # Mouse capture
        self.mouse_captured = False
        self.left_down = False

        pyglet.clock.schedule_interval(self.update, 1/120.0)

    # ---------- Game flow ----------
    def start_game(self):
        self.player_score = 0
        self.ai_score = 0
        self.winner_text = ""
        self.mode = GameMode.PLAYING
        self.ball.reset(toward_player=bool(random.getrandbits(1)))
        if S.CAPTURE_MOUSE_ON_PLAY:
            self.set_exclusive_mouse(True)
            self.mouse_captured = True

    def pause_toggle(self):
        if self.mode == GameMode.PLAYING:
            self.mode = GameMode.PAUSED
        elif self.mode == GameMode.PAUSED:
            self.mode = GameMode.PLAYING

    def score_point(self, player_scored: bool):
        if player_scored:
            self.player_score += 1
        else:
            self.ai_score += 1
        self.last_score_time = time.time()
        self.mode = GameMode.ROUND_OVER
        self.round_over = True
        self.ball.reset(toward_player=not player_scored)
        # win?
        if self.player_score >= S.POINTS_TO_WIN or self.ai_score >= S.POINTS_TO_WIN:
            self.mode = GameMode.GAME_OVER
            self.winner_text = "You Win!" if self.player_score > self.ai_score else "AI Wins!"

    def restart_round(self):
        self.mode = GameMode.PLAYING
        # ball was already reset in score_point

    # ---------- Input ----------
    def on_key_press(self, symbol, modifiers):
        if self.mode == GameMode.MENU:
            action = self.menu.on_key_press(symbol)
            if action == "start":
                self.start_game()
            elif action == "quit":
                pyglet.app.exit()
        elif self.mode in (GameMode.PLAYING, GameMode.PAUSED, GameMode.ROUND_OVER, GameMode.GAME_OVER):
            if symbol == pyglet.window.key.P:
                self.pause_toggle()
            elif symbol == pyglet.window.key.ESCAPE:
                if self.mode == GameMode.PLAYING:
                    self.mode = GameMode.PAUSED
                elif self.mode in (GameMode.PAUSED, GameMode.ROUND_OVER, GameMode.GAME_OVER):
                    self.mode = GameMode.MENU
            elif symbol == pyglet.window.key.R:
                if self.mode in (GameMode.ROUND_OVER, GameMode.GAME_OVER):
                    # restart whole game if game over
                    if self.mode == GameMode.GAME_OVER:
                        self.start_game()
                    else:
                        self.restart_round()

    def on_mouse_press(self, x, y, button, modifiers):
        if button == pyglet.window.mouse.LEFT:
            self.left_down = True
            if not self.mouse_captured:
                self.set_exclusive_mouse(True)
                self.mouse_captured = True

    def on_mouse_release(self, x, y, button, modifiers):
        if button == pyglet.window.mouse.LEFT:
            self.left_down = False
            if self.mouse_captured:
                self.set_exclusive_mouse(False)
                self.mouse_captured = False

    def on_mouse_motion(self, x, y, dx, dy):
        if self.mode != GameMode.PLAYING:
            return
        if self.mouse_captured:
            self.player.x = clamp(self.player.x + dx * S.PLAYER_MOUSE_SENS, -S.COURT_HALF_WIDTH + self.player.w/2, S.COURT_HALF_WIDTH - self.player.w/2)
            self.player.y = clamp(self.player.y + dy * S.PLAYER_MOUSE_SENS, -S.COURT_HALF_HEIGHT + self.player.h/2, S.COURT_HALF_HEIGHT - self.player.h/2)

    # ---------- Update ----------
    def update(self, dt):
        if self.mode != GameMode.PLAYING:
            return

        # Keyboard control
        vx = (self.keys[pyglet.window.key.D] - self.keys[pyglet.window.key.A])
        vy = (self.keys[pyglet.window.key.W] - self.keys[pyglet.window.key.S])
        self.player.x = clamp(self.player.x + vx * S.PADDLE_SPEED * dt, -S.COURT_HALF_WIDTH + self.player.w/2, S.COURT_HALF_WIDTH - self.player.w/2)
        self.player.y = clamp(self.player.y + vy * S.PADDLE_SPEED * dt, -S.COURT_HALF_HEIGHT + self.player.h/2, S.COURT_HALF_HEIGHT - self.player.h/2)

        # Ball
        self.ball.update(dt)

        # AI update with simple delayed tracking
        if (time.time() - self.ai_last_update) >= S.AI_REACTION_DELAY:
            self.ai_last_update = time.time()
            # Predict target where ball crosses AI paddle z, with some noise
            if self.ball.vz < 0:  # moving toward AI (more negative z)
                t = (self.ai.z - self.ball.z) / (self.ball.vz * self.ball.speed) if self.ball.vz != 0 else 0
                target_x = self.ball.x + self.ball.vx * self.ball.speed * t
                target_y = self.ball.y + self.ball.vy * self.ball.speed * t
                # reflect off walls prediction (roughly)
                def reflect(pos, vel, half):
                    if pos < -half: pos = -half + (-half - pos)
                    if pos >  half: pos =  half - (pos - half)
                    return pos
                target_x = reflect(target_x, self.ball.vx, S.COURT_HALF_WIDTH)
                target_y = reflect(target_y, self.ball.vy, S.COURT_HALF_HEIGHT)
                # add error
                target_x += (random.random()-0.5) * S.AI_ERROR * S.PADDLE_WIDTH
                target_y += (random.random()-0.5) * S.AI_ERROR * S.PADDLE_HEIGHT
                self.ai_target_x = clamp(target_x, -S.COURT_HALF_WIDTH + self.ai.w/2, S.COURT_HALF_WIDTH - self.ai.w/2)
                self.ai_target_y = clamp(target_y, -S.COURT_HALF_HEIGHT + self.ai.h/2, S.COURT_HALF_HEIGHT - self.ai.h/2)
            else:
                self.ai_target_x = 0.0
                self.ai_target_y = 0.0

        # Move AI toward target
        dx = self.ai_target_x - self.ai.x
        dy = self.ai_target_y - self.ai.y
        dist = math.hypot(dx, dy)
        if dist > 1e-3:
            step = min(S.AI_MAX_SPEED*dt, dist)
            self.ai.x += dx/dist * step
            self.ai.y += dy/dist * step

        # Collisions with paddles
        if self.ball.collide_paddle(self.player):
            pass
        if self.ball.collide_paddle(self.ai):
            pass

        # Scoring: if ball goes past paddles
        if self.ball.z > (S.COURT_DEPTH_NEAR + 2.0):
            # Player missed -> AI scores
            self.score_point(player_scored=False)
        elif self.ball.z < (S.COURT_DEPTH_FAR - 2.0):
            # AI missed -> player scores
            self.score_point(player_scored=True)

    # ---------- Draw ----------
    def on_draw(self):
        self.clear()
        clear_color(S.COLOR_BG)
        gl.glEnable(gl.GL_DEPTH_TEST)
        set_3d(self.width, self.height)
        # camera
        gl.glLoadIdentity()
        pyglet.gl.gluLookAt(self.eye[0], self.eye[1], self.eye[2],
                            self.center[0], self.center[1], self.center[2],
                            0.0, 1.0, 0.0)

        # Court wireframe/grid
        draw_floor_grid()

        # Draw paddles and ball
        draw_paddle(self.player, S.COLOR_PADDLE_PLAYER)
        draw_paddle(self.ai, S.COLOR_PADDLE_AI)
        draw_cube(self.ball.x, self.ball.y, self.ball.z, self.ball.size, S.COLOR_BALL)

        # 2D overlay
        set_2d(self.width, self.height)
        gl.glDisable(gl.GL_DEPTH_TEST)

        # Score
        tb = TextBatch()
        tb.add_label(f"{self.player_score}", x=self.width*0.25, y=self.height-40, font_size=36)
        tb.add_label(f"{self.ai_score}", x=self.width*0.75, y=self.height-40, font_size=36)

        if self.mode == GameMode.MENU:
            self.menu.draw()
        elif self.mode == GameMode.PAUSED:
            tb.add_label("Paused", x=self.width/2, y=self.height*0.62, font_size=42)
            tb.add_label("Press P to resume, Esc for menu", x=self.width/2, y=self.height*0.62-48, font_size=20)
        elif self.mode == GameMode.ROUND_OVER:
            tb.add_label("Point!", x=self.width/2, y=self.height*0.62, font_size=42)
            tb.add_label("Press R to continue", x=self.width/2, y=self.height*0.62-48, font_size=20)
        elif self.mode == GameMode.GAME_OVER:
            tb.add_label(self.winner_text, x=self.width/2, y=self.height*0.62, font_size=42)
            tb.add_label("Press R to restart, Esc for menu", x=self.width/2, y=self.height*0.62-48, font_size=20)

        if S.SHOW_FPS:
            tb.add_label(f"{pyglet.clock.get_fps():.1f} FPS", x=10, y=10, anchor_x='left', anchor_y='bottom', font_size=12)
        tb.draw()

    def on_resize(self, width, height):
        super().on_resize(width, height)

def run():
    app = GameApp()
    pyglet.app.run()
