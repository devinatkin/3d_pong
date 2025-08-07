import pyglet
from pyglet import gl
from typing import Tuple
from . import settings as S

def set_3d(width, height):
    aspect = width / float(height)
    gl.glViewport(0, 0, width, height)
    gl.glMatrixMode(gl.GL_PROJECTION)
    gl.glLoadIdentity()
    pyglet.gl.gluPerspective(S.FOV_DEGREES, aspect, S.Z_NEAR, S.Z_FAR)
    gl.glMatrixMode(gl.GL_MODELVIEW)
    gl.glLoadIdentity()

def set_2d(width, height):
    gl.glViewport(0, 0, width, height)
    gl.glMatrixMode(gl.GL_PROJECTION)
    gl.glLoadIdentity()
    gl.glOrtho(0, width, 0, height, -1, 1)
    gl.glMatrixMode(gl.GL_MODELVIEW)
    gl.glLoadIdentity()

def clear_color(rgb):
    gl.glClearColor(*rgb, 1.0)

def draw_cube(cx, cy, cz, size, color: Tuple[float,float,float]):
    s = size/2.0
    gl.glColor3f(*color)
    gl.glBegin(gl.GL_QUADS)
    # +X
    gl.glVertex3f(cx+s, cy-s, cz-s); gl.glVertex3f(cx+s, cy+s, cz-s); gl.glVertex3f(cx+s, cy+s, cz+s); gl.glVertex3f(cx+s, cy-s, cz+s)
    # -X
    gl.glVertex3f(cx-s, cy-s, cz-s); gl.glVertex3f(cx-s, cy-s, cz+s); gl.glVertex3f(cx-s, cy+s, cz+s); gl.glVertex3f(cx-s, cy+s, cz-s)
    # +Y
    gl.glVertex3f(cx-s, cy+s, cz-s); gl.glVertex3f(cx-s, cy+s, cz+s); gl.glVertex3f(cx+s, cy+s, cz+s); gl.glVertex3f(cx+s, cy+s, cz-s)
    # -Y
    gl.glVertex3f(cx-s, cy-s, cz-s); gl.glVertex3f(cx+s, cy-s, cz-s); gl.glVertex3f(cx+s, cy-s, cz+s); gl.glVertex3f(cx-s, cy-s, cz+s)
    # +Z
    gl.glVertex3f(cx-s, cy-s, cz+s); gl.glVertex3f(cx+s, cy-s, cz+s); gl.glVertex3f(cx+s, cy+s, cz+s); gl.glVertex3f(cx-s, cy+s, cz+s)
    # -Z
    gl.glVertex3f(cx-s, cy-s, cz-s); gl.glVertex3f(cx-s, cy+s, cz-s); gl.glVertex3f(cx+s, cy+s, cz-s); gl.glVertex3f(cx+s, cy-s, cz-s)
    gl.glEnd()

def draw_paddle(paddle, color):
    gl.glColor3f(*color)
    # Draw as a thin box (thickness along z)
    w, h, t = paddle.w, paddle.h, paddle.thickness
    x0, y0, z0 = paddle.x - w/2, paddle.y - h/2, paddle.z - t/2
    x1, y1, z1 = paddle.x + w/2, paddle.y + h/2, paddle.z + t/2

    gl.glBegin(gl.GL_QUADS)
    # front/back faces (z)
    gl.glVertex3f(x0, y0, z1); gl.glVertex3f(x1, y0, z1); gl.glVertex3f(x1, y1, z1); gl.glVertex3f(x0, y1, z1)
    gl.glVertex3f(x0, y0, z0); gl.glVertex3f(x0, y1, z0); gl.glVertex3f(x1, y1, z0); gl.glVertex3f(x1, y0, z0)
    # sides
    gl.glVertex3f(x0, y0, z0); gl.glVertex3f(x0, y0, z1); gl.glVertex3f(x0, y1, z1); gl.glVertex3f(x0, y1, z0)
    gl.glVertex3f(x1, y0, z0); gl.glVertex3f(x1, y1, z0); gl.glVertex3f(x1, y1, z1); gl.glVertex3f(x1, y0, z1)
    # top/bottom
    gl.glVertex3f(x0, y1, z0); gl.glVertex3f(x0, y1, z1); gl.glVertex3f(x1, y1, z1); gl.glVertex3f(x1, y1, z0)
    gl.glVertex3f(x0, y0, z0); gl.glVertex3f(x1, y0, z0); gl.glVertex3f(x1, y0, z1); gl.glVertex3f(x0, y0, z1)
    gl.glEnd()

def draw_floor_grid():
    if not S.DRAW_FLOOR_GRID:
        return
    gl.glColor3f(*S.COLOR_LINES)
    gl.glBegin(gl.GL_LINES)
    y = -S.COURT_HALF_HEIGHT
    z = (S.COURT_DEPTH_FAR - 2.0)
    # Perimeter rectangle
    for (x0,y0,z0,x1,y1,z1) in [
        (-S.COURT_HALF_WIDTH, -S.COURT_HALF_HEIGHT, z,  S.COURT_HALF_WIDTH, -S.COURT_HALF_HEIGHT, z),
        ( S.COURT_HALF_WIDTH, -S.COURT_HALF_HEIGHT, z,  S.COURT_HALF_WIDTH,  S.COURT_HALF_HEIGHT, z),
        ( S.COURT_HALF_WIDTH,  S.COURT_HALF_HEIGHT, z, -S.COURT_HALF_WIDTH,  S.COURT_HALF_HEIGHT, z),
        (-S.COURT_HALF_WIDTH,  S.COURT_HALF_HEIGHT, z, -S.COURT_HALF_WIDTH, -S.COURT_HALF_HEIGHT, z),
    ]:
        gl.glVertex3f(x0,y0,z0); gl.glVertex3f(x1,y1,z1)
    # Center line (z averaging)
    gl.glVertex3f(-S.COURT_HALF_WIDTH, 0, (S.COURT_DEPTH_NEAR+S.COURT_DEPTH_FAR)/2)
    gl.glVertex3f( S.COURT_HALF_WIDTH, 0, (S.COURT_DEPTH_NEAR+S.COURT_DEPTH_FAR)/2)
    gl.glEnd()

class TextBatch:
    def __init__(self):
        self.batch = pyglet.graphics.Batch()
        self.labels = []

    def add_label(self, text, x, y, anchor_x='center', anchor_y='center', font_size=24, color=S.COLOR_TEXT):
        col = tuple(int(c*255) for c in (*color,1.0))
        lbl = pyglet.text.Label(text, x=x, y=y, anchor_x=anchor_x, anchor_y=anchor_y,
                                font_size=font_size, color=col, batch=self.batch)
        self.labels.append(lbl)
        return lbl

    def draw(self):
        self.batch.draw()
