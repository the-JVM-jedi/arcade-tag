import random
import arcade

WORLD_GRID_DIMENSIONS = 10
WORLD_GRID_UNIT_SQUARE_SIZE = 128
PLATFORM = "Platform"
OBSTACLE = "Obstacle"
COIN = "Coin"
PLATFORM_OBJECT = "Platform_Object"

WORLD_GRID_ENTITIES = {
    "Empty": 0,
    PLATFORM: 1,
    OBSTACLE: 2,
    COIN: 3,
    PLATFORM_OBJECT: 4
}
SPRITE_OPTIONS = {
    "grass_platform": ":resources:images/tiles/grassMid.png",
    OBSTACLE: ":resources:images/tiles/boxCrate_double.png"
}
class ObstacleMatrix():
    def __init__(self, default_value):
        self.width = WORLD_GRID_DIMENSIONS
        self.height = WORLD_GRID_DIMENSIONS
        self.matrix = [default_value] * (self.height*self.width)
        self.populate_matrix()
        #breakpoint()
    
    def _get_index(self, row, column):
        """Internal helper to convert 2D coords to 1D index."""
        if not (0 <= column <= self.width and 0 <= row <= self.height):
            raise IndexError(f"Coords ({column}, {row}) out of range for {self.width}x{self.height} grid")
        return (row-1)*self.width + column - 1

    def get(self, row, column):
        return self.matrix[self._get_index(row, column)]
    
    def _get_row_from_index(self, index):
        #for every row, there are columns indices
        #meaning multiple indices return the same row
        #if you do index/width the integer part of the answer is the row-1
        # eg 5/3 = 1.something meaning it is in row 2=1+1.
        # or 10/3 = 3.something meaning it is in row 4=3+1
        index = index + 1
        if index < self.width:
            return 1
        if (index%self.width) > 0:
            return (index // self.width) + 1
        else:
            return int(index/self.width)
    
    def _get_column_from_index(self, index):
        #if you do index%width you get column
        index = index + 1
        if index <= self.width:
            return index
        modulus = index % self.width
        if modulus > 0:
            return modulus
        if modulus == 0:
            return self.width

    def _random_entity(self):
        options = [0,1,2,4]
        return random.choice(options)

    def populate_matrix(self):
        rows = WORLD_GRID_DIMENSIONS
        for row in range(1, rows+1):
            if self._non_empty_row():
                self._populate_rows(row) #Random column

    def _non_empty_row(self):
        return random.choice([False, True])
    
    def _populate_rows(self, row):
        #make a grid square in this row non-empty
        #select a column
        column = random.choice(list(range(1, WORLD_GRID_DIMENSIONS+1)))
        while row > 1:
            #stay in this row or move to the next row
            if random.choice([True, False]):
                #has to evolve a certain way.
                #random if it is the first column in a row
                #reachable from the previous column if not first within the same row.
                column = self._choose_column(column)
                self._populate_grid_square(row, column)
            else:
                row = row-1
                #if the column was shifted by two grids from the last painted we need to revert it. 
                #Essentially the choice of column needs to be made together with the choice of staying the row
                self._populate_grid_square(row, column, self._random_entity())
            column = self._choose_column(column)

        for x in range(1, WORLD_GRID_DIMENSIONS):
            self._populate_grid_square(1, x, type=1)
        
        return

    def _choose_column(self, column):
        if column == 1:
            return column + 1
        if column == WORLD_GRID_DIMENSIONS:
            return column - 1
        else:
            column_1 = column - 1
            column_2 = column + 1
            return random.choice([column_1, column_2])

    def _populate_grid_square(self, row, column, type=None):
        index = self._get_index(row, column)
        if type == None:
            self.matrix[index] = self._random_entity()
        else:
            self.matrix[index] = type
        return


class WorldCoordinates():
    def __init__(self):
        self.obstacle_matrix = ObstacleMatrix(0)
        self._get_world_coordinates()
    coordinate_object_dict = {}
    def _get_world_coordinates(self):
        for x in range(len(self.obstacle_matrix.matrix)):
            row = self.obstacle_matrix._get_row_from_index(x)
            column = self.obstacle_matrix._get_column_from_index(x)
            if  self.obstacle_matrix.get(row, column) >= 1:
                world_coordinates = self._convert_grid_to_coordinates(row, column)
                self.coordinate_object_dict.update({world_coordinates: self.obstacle_matrix.get(row, column)})
    
    def _convert_grid_to_coordinates(self, row, column):
        x = (column-1) * WORLD_GRID_UNIT_SQUARE_SIZE
        y = (row-1) * WORLD_GRID_UNIT_SQUARE_SIZE
        return x,y
