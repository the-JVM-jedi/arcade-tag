import arcade

# --- World Geometry ---
GRID_UNIT_SIZE = 80
GRID_DIM_X = 20
GRID_DIM_Y = 9
UI_BANNER_HEIGHT = 80

SCREEN_WIDTH = GRID_DIM_X * GRID_UNIT_SIZE
SCREEN_HEIGHT = (GRID_DIM_Y * GRID_UNIT_SIZE) + UI_BANNER_HEIGHT
SCREEN_TITLE = "Game of Tag"

# --- Proportions & Scaling ---
TILE_SCALING = GRID_UNIT_SIZE / 128
SPRITE_SCALING = (GRID_UNIT_SIZE * 0.75) / 128 

# --- Snappy Physics ---
GRAVITY = 0.7
JUMP_SPEED = 18
MOVE_SPEED = 4
BOOST_SPEED = 8
COIN_THRESHOLD = 5
TAG_TIMER_START = 20.0
TAG_COOLDOWN = 1.5

# Abstract Commands
CMD_LEFT, CMD_RIGHT, CMD_UP, CMD_STOP = "LEFT", "RIGHT", "UP", "STOP"

# Assets
PATH_PLAYER_1 = ":resources:images/animated_characters/female_adventurer/femaleAdventurer"
PATH_PLAYER_2 = ":resources:images/animated_characters/male_adventurer/maleAdventurer"
PATH_PLATFORM = ":resources:images/tiles/grassMid.png"
PATH_OBSTACLE = ":resources:images/tiles/boxCrate_double.png"
PATH_COIN = ":resources:images/items/gold_1.png"

# --- AI Brain Tuning ---
AI_REACTION_TIME        = 0.05
AI_STUCK_TIME_LIMIT     = 0.5
AI_ESCAPE_TIME_LIMIT    = 1.0
AI_STUCK_VEL_LIMIT      = 0.5
AI_JUMP_GAP_HEIGHT      = 50
AI_ALIGN_GAP_WIDTH      = 25
AI_JUMP_COOLDOWN_TIME   = 0.2
AI_COIN_BASE_REWARD     = 1000
AI_COIN_RISK_MODIFIER   = 0.6
AI_SCREEN_EDGE_MARGIN   = 50
AI_STUCK_DISPLACEMENT_LIMIT = 1.0
AI_CEILING_DETECTION_DIST = 100
AI_EDGE_FINDER_RANGE      = 3
AI_FEAR_RADIUS = 350
AI_STALL_HEIGHT = 400