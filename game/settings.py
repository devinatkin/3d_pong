# Global settings for 3D Pong

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_CAPTION = "3D Pong (pyglet)"
FULLSCREEN = False
VSYNC = True

# World / camera
FOV_DEGREES = 70.0
Z_NEAR = 0.5
Z_FAR = 200.0

# Court dimensions (world units)
COURT_HALF_WIDTH = 12.0
COURT_HALF_HEIGHT = 7.0
COURT_DEPTH_NEAR = -8.0   # player's paddle z
COURT_DEPTH_FAR  = -70.0  # AI paddle z (further away)

# Paddles
PADDLE_WIDTH = 5.0
PADDLE_HEIGHT = 3.0
PADDLE_THICKNESS = 0.5
PADDLE_SPEED = 35.0   # keyboard speed (units/sec)
PLAYER_MOUSE_SENS = 0.06  # mouse to world sensitivity

# Ball
BALL_SIZE = 1.2
BALL_SPEED_START = 28.0
BALL_SPEED_INC = 1.2      # speed multiplier every paddle hit
BALL_MAX_SPEED = 90.0

# Scoring
POINTS_TO_WIN = 7
SCORE_FLASH_TIME = 1.0

# AI
AI_TRACK_STIFFNESS = 3.5  # larger -> follows faster
AI_MAX_SPEED = 26.0
AI_REACTION_DELAY = 0.10  # seconds
AI_ERROR = 0.6            # random error applied to target

# UI
DRAW_FLOOR_GRID = True
CAPTURE_MOUSE_ON_PLAY = False  # auto-capture mouse when starting gameplay
SHOW_FPS = False

# Colors (r,g,b)
COLOR_BG = (0.04, 0.05, 0.10)
COLOR_LINES = (0.25, 0.6, 0.9)
COLOR_PADDLE_PLAYER = (0.2, 0.9, 0.4)
COLOR_PADDLE_AI = (0.9, 0.3, 0.3)
COLOR_BALL = (1.0, 0.95, 0.85)
COLOR_TEXT = (0.95, 0.95, 0.95)
COLOR_HILITE = (0.3, 0.85, 1.0)
