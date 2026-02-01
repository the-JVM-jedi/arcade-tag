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
BOOST_SPEED = 6
COIN_THRESHOLD = 5
TAG_TIMER_START = 30.0
TAG_COOLDOWN = 1.5

# Abstract Commands
CMD_LEFT, CMD_RIGHT, CMD_UP, CMD_STOP = "LEFT", "RIGHT", "UP", "STOP"

# Assets
PATH_PLAYER_1 = ":resources:images/animated_characters/female_adventurer/femaleAdventurer"
PATH_PLAYER_2 = ":resources:images/animated_characters/male_adventurer/maleAdventurer"
PATH_PLATFORM = ":resources:images/tiles/grassMid.png"
PATH_OBSTACLE = ":resources:images/tiles/boxCrate_double.png"
PATH_COIN = ":resources:images/items/gold_1.png"
PATH_P1 = ":resources:images/animated_characters/female_adventurer/femaleAdventurer"
PATH_CPU = ":resources:images/animated_characters/robot/robot"

# --- Animation Settings (Meta-programming) ---
# Higher number = slower leg movement
ANIMATION_SPEED_DIVISOR = 4 
WALK_FRAME_COUNT = 8

# --- AI Brain Tuning (Meta-Parameters) ---
AI_REACTION_TIME        = 0.05
AI_STUCK_TIME_LIMIT     = 0.5 
AI_ESCAPE_TIME_LIMIT    = 0.8
AI_STUCK_VEL_LIMIT      = 0.5
AI_JUMP_GAP_HEIGHT      = 40   # Reduced to trigger climbing earlier
AI_ALIGN_GAP_WIDTH      = 40   # Increased to prevent horizontal "shaking"
AI_JUMP_COOLDOWN_TIME   = 0.2
AI_COIN_BASE_REWARD     = 1000
AI_COIN_RISK_MODIFIER   = 0.6
AI_SCREEN_EDGE_MARGIN   = 50
AI_STUCK_DISPLACEMENT_LIMIT = 1.0
AI_CEILING_DETECTION_DIST = 70 # Look exactly at the tile above (80px grid)
AI_EDGE_FINDER_RANGE      = 10 # Scan wider for the 20-column map
AI_FEAR_RADIUS = 350
AI_STALL_HEIGHT = 400