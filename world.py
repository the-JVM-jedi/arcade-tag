import random
from settings import GRID_DIM_X, GRID_DIM_Y, GRID_UNIT_SIZE

PLATFORM, OBSTACLE, COIN, PLATFORM_OBJECT = 1, 2, 3, 4

# Map Pool: Orthogonal data structure for levels
MAPS = [
    [  # Map 0: Staggered Staircase Design
        "PPPPPPPPPPPPPPPPPPPP",  # Floor
        "....................",
        "....PPP......PPP....",  # Offset platforms
        "..........PP........",
        "..X....PP........X..",  # Use X for high ground perches
        "....PP........PP....",
        "..........X.........",  # Center focal point
        "...PP..........PP...",
        "X..........P.......X",
    ],
    [  # Map 1:
        "PPPPPPPPPPPPPPPPPPPP",
        "....................",
        ".PP.....PPPP.....PP.",  # Row 3: Large gap in center
        "....................",
        ".....PP......PP.....",  # Row 5: Large gaps on sides
        "....................",
        ".PP.....PPPP.....PP.",  # Row 7
        "....................",
        "X..................X",  # Row 9
    ],
]


class ObstacleMatrix:
    def __init__(self, map_index):
        self.width = GRID_DIM_X
        self.height = GRID_DIM_Y
        self.matrix = [0] * (self.height * self.width)
        self.map_data = MAPS[map_index]
        self.populate_matrix()

    def get(self, row, column):
        return self.matrix[(row - 1) * self.width + column - 1]

    def _get_row_from_index(self, index):
        index += 1
        return (
            1
            if index < self.width
            else (
                index // self.width
                if index % self.width == 0
                else (index // self.width) + 1
            )
        )

    def _get_column_from_index(self, index):
        index += 1
        modulus = index % self.width
        return self.width if modulus == 0 else modulus

    def populate_matrix(self):
        for row_idx, row_str in enumerate(self.map_data):
            row_num = row_idx + 1
            for col_idx, char in enumerate(row_str):
                col_num = col_idx + 1
                val = 0
                if char.upper() == "P":
                    val = PLATFORM
                elif char.upper() == "O":
                    val = OBSTACLE
                elif char.upper() == "X":
                    val = PLATFORM_OBJECT
                self.matrix[(row_num - 1) * self.width + col_num - 1] = val


class WorldCoordinates:
    def __init__(self, map_index):
        self.obstacle_matrix = ObstacleMatrix(map_index)
        self.coordinate_object_dict = {}
        for idx in range(len(self.obstacle_matrix.matrix)):
            row = self.obstacle_matrix._get_row_from_index(idx)
            col = self.obstacle_matrix._get_column_from_index(idx)
            val = self.obstacle_matrix.get(row, col)
            if val >= 1:
                x = (col - 1) * GRID_UNIT_SIZE
                y = (row - 1) * GRID_UNIT_SIZE
                self.coordinate_object_dict[(x, y)] = val

    def get_entity_at_pixel(self, x, y):
        grid_x = int(x // GRID_UNIT_SIZE) + 1
        grid_y = int(y // GRID_UNIT_SIZE) + 1
        if 1 <= grid_x <= GRID_DIM_X and 1 <= grid_y <= GRID_DIM_Y:
            return self.obstacle_matrix.get(grid_y, grid_x)
        return 0


class CoinService:
    def __init__(self, world_coords):
        self.spawn_points = []
        for pos, val in world_coords.coordinate_object_dict.items():
            if val in [PLATFORM, PLATFORM_OBJECT]:
                self.spawn_points.append(
                    (pos[0] + GRID_UNIT_SIZE // 2, pos[1] + GRID_UNIT_SIZE)
                )

    def refresh_coins(self, coin_list):
        if sum(1 for c in coin_list if c.visible) < 10:
            for coin in coin_list:
                if not coin.visible:
                    coin.position = random.choice(self.spawn_points)
                    coin.visible = True
                    break
