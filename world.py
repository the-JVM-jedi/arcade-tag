import random
from settings import GRID_DIM_X, GRID_DIM_Y, GRID_UNIT_SIZE

PLATFORM, OBSTACLE, COIN, PLATFORM_OBJECT = 1, 2, 3, 4

# Design: 16 wide by 9 high
# P = Platform, O = Obstacle, X = Platform+Box (High Ground)
LEVEL_MAP = [
    "PPPPXPXPPPPXPPPP", # Row 1: Solid Floor
    "....O...........", # Row 2: Air
    ".X............X.", # Row 3: Corner boost points
    "......PPPPPP....", # Row 4: Central bridge
    ".PXP............", # Row 5
    "..PPP......PPP..", # Row 6: Side islands
    ".......XX.......", # Row 7: Center high tower
    "....P......P....", # Row 8
    "X..............X", # Row 9: Extreme corner perches
]

class ObstacleMatrix:
    def __init__(self):
        self.width = GRID_DIM_X
        self.height = GRID_DIM_Y
        self.matrix = [0] * (self.height * self.width)
        self.populate_matrix()

    def get(self, row, column):
        return self.matrix[(row - 1) * self.width + column - 1]

    def populate_matrix(self):
        for row_idx, row_str in enumerate(LEVEL_MAP):
            row_num = row_idx + 1
            for col_idx, char in enumerate(row_str):
                col_num = col_idx + 1
                val = 0
                if char == "P": val = PLATFORM
                elif char == "O": val = OBSTACLE
                elif char == "X": val = PLATFORM_OBJECT
                self.matrix[(row_num - 1) * self.width + col_num - 1] = val

class WorldCoordinates:
    def __init__(self):
        self.obstacle_matrix = ObstacleMatrix()
        self.coordinate_object_dict = {}
        for idx in range(len(self.obstacle_matrix.matrix)):
            row = (idx // GRID_DIM_X) + 1
            col = (idx % GRID_DIM_X) + 1
            val = self.obstacle_matrix.get(row, col)
            if val >= 1:
                x = (col - 1) * GRID_UNIT_SIZE
                y = (row - 1) * GRID_UNIT_SIZE
                self.coordinate_object_dict[(x, y)] = val

class CoinService:
    def __init__(self, world_coords):
        self.spawn_points = []
        for pos, val in world_coords.coordinate_object_dict.items():
            if val in [PLATFORM, PLATFORM_OBJECT]:
                # Coins sit slightly inside the grid square top
                self.spawn_points.append((pos[0] + GRID_UNIT_SIZE//2, pos[1] + GRID_UNIT_SIZE))

    def refresh_coins(self, coin_list):
        active_count = sum(1 for c in coin_list if c.visible)
        if active_count < 10: # Keep 5 coins active at all times
            for coin in coin_list:
                if not coin.visible:
                    coin.position = random.choice(self.spawn_points)
                    coin.visible = True
                    break