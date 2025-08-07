from dataclasses import dataclass, field
from typing import Tuple
import random
import math

from . import settings as S

Vec3 = Tuple[float, float, float]

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

@dataclass
class Paddle:
    x: float
    y: float
    z: float
    w: float = S.PADDLE_WIDTH
    h: float = S.PADDLE_HEIGHT
    thickness: float = S.PADDLE_THICKNESS
    color: Tuple[float, float, float] = (1,1,1)

    def aabb(self):
        return (self.x - self.w/2, self.y - self.h/2, self.z - self.thickness/2,
                self.x + self.w/2, self.y + self.h/2, self.z + self.thickness/2)

@dataclass
class Ball:
    x: float
    y: float
    z: float
    vx: float
    vy: float
    vz: float
    size: float = S.BALL_SIZE
    color: Tuple[float, float, float] = S.COLOR_BALL
    speed: float = field(default=S.BALL_SPEED_START)

    def reset(self, toward_player: bool):
        self.x, self.y = 0.0, 0.0
        self.z = (S.COURT_DEPTH_NEAR + S.COURT_DEPTH_FAR) * 0.5
        # Randomize initial direction
        angle_xy = random.uniform(-0.6, 0.6)
        # Forward is toward AI (more negative z); toward_player reverses
        dir_z = -1.0 if not toward_player else 1.0
        self.vx = math.sin(angle_xy) * 0.5
        self.vy = math.cos(angle_xy) * 0.35
        self.vz = dir_z * 1.0
        self.norm_velocity()
        self.speed = S.BALL_SPEED_START

    def norm_velocity(self):
        mag = math.sqrt(self.vx*self.vx + self.vy*self.vy + self.vz*self.vz)
        if mag < 1e-6:
            self.vx, self.vy, self.vz = 0.4, 0.2, -0.9
            mag = math.sqrt(self.vx*self.vx + self.vy*self.vy + self.vz*self.vz)
        self.vx /= mag; self.vy /= mag; self.vz /= mag

    def update(self, dt: float):
        self.x += self.vx * self.speed * dt
        self.y += self.vy * self.speed * dt
        self.z += self.vz * self.speed * dt

        # Bounce on walls (x,y bounds); z handled by paddles/score
        if self.x - self.size/2 <= -S.COURT_HALF_WIDTH:
            self.x = -S.COURT_HALF_WIDTH + self.size/2
            self.vx *= -1
        elif self.x + self.size/2 >= S.COURT_HALF_WIDTH:
            self.x = S.COURT_HALF_WIDTH - self.size/2
            self.vx *= -1

        if self.y - self.size/2 <= -S.COURT_HALF_HEIGHT:
            self.y = -S.COURT_HALF_HEIGHT + self.size/2
            self.vy *= -1
        elif self.y + self.size/2 >= S.COURT_HALF_HEIGHT:
            self.y = S.COURT_HALF_HEIGHT - self.size/2
            self.vy *= -1

    def collide_paddle(self, paddle: Paddle) -> bool:
        # AABB collision
        px0, py0, pz0, px1, py1, pz1 = paddle.aabb()
        bx0, by0, bz0 = self.x - self.size/2, self.y - self.size/2, self.z - self.size/2
        bx1, by1, bz1 = self.x + self.size/2, self.y + self.size/2, self.z + self.size/2

        overlap = (bx0 <= px1 and bx1 >= px0 and
                   by0 <= py1 and by1 >= py0 and
                   bz0 <= pz1 and bz1 >= pz0)
        if not overlap:
            return False

        # Reflect primarily on z (as plane hit), with "english" from hit offset
        # Compute hit offset relative to paddle center to add spin
        offx = (self.x - paddle.x) / (paddle.w/2)
        offy = (self.y - paddle.y) / (paddle.h/2)
        self.vz *= -1.0
        self.vx += offx * 0.5
        self.vy += offy * 0.5
        self.norm_velocity()
        # Speed up slightly per hit
        self.speed = min(self.speed * S.BALL_SPEED_INC, S.BALL_MAX_SPEED)
        # Nudge ball out of paddle to avoid re-collide
        if self.vz < 0:
            self.z = pz0 - self.size/2 - 0.01
        else:
            self.z = pz1 + self.size/2 + 0.01
        return True
