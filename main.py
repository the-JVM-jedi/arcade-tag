"""
Platformer Game

python -m arcade.examples.platform_tutorial.02_draw_sprites
"""
import arcade
from world import (
    WorldCoordinates, ObstacleMatrix,
    WORLD_GRID_ENTITIES, SPRITE_OPTIONS,
    PLATFORM, PLATFORM_OBJECT, OBSTACLE,
    WORLD_GRID_UNIT_SQUARE_SIZE)
# Constants
WINDOW_WIDTH = 960
WINDOW_HEIGHT = 960
WINDOW_TITLE = "Platformer"

TILE_SCALING = 0.75
OBSTACLE_SCALING = 0.75 * 0.75
PLATFORM_SCALING = 0.75 * 0.25

class GameView(arcade.Window):
    """
    Main application class.
    """

    def __init__(self):

        # Call the parent class and set up the window
        super().__init__(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)

        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self._generate_sprite_list()
        #breakpoint()
        self.background_color = arcade.csscolor.CORNFLOWER_BLUE

    def _generate_sprite_list(self):
        world_coordinates = WorldCoordinates()
        #breakpoint()
        for x in world_coordinates.coordinate_object_dict:
            if world_coordinates.coordinate_object_dict.get(x) == WORLD_GRID_ENTITIES.get(PLATFORM):
                entity = arcade.Sprite(SPRITE_OPTIONS.get("grass_platform"), scale=TILE_SCALING)
                left, bottom = x
                entity.height = entity.height * PLATFORM_SCALING
                entity.position = (left, bottom)
                print(f"Only surface: {entity.size}")
                print(entity.size)
                self.wall_list.append(entity)
            if world_coordinates.coordinate_object_dict.get(x) == WORLD_GRID_ENTITIES.get(OBSTACLE):
                entity = arcade.Sprite(SPRITE_OPTIONS.get(OBSTACLE), scale=OBSTACLE_SCALING)
                left, bottom = x
                entity.position = (left, bottom)
                print(f"Only object: {entity.size}")
                self.wall_list.append(entity)
            if world_coordinates.coordinate_object_dict.get(x) == WORLD_GRID_ENTITIES.get(PLATFORM_OBJECT):
                entity_1 = arcade.Sprite(SPRITE_OPTIONS.get("grass_platform"), scale=TILE_SCALING)
                left, bottom = x
                entity_1.position = (left, bottom)
                entity_1.height = entity_1.height * PLATFORM_SCALING 
                entity_2 = arcade.Sprite(SPRITE_OPTIONS.get(OBSTACLE), scale=OBSTACLE_SCALING)
                entity_2.position = (left, bottom)
                entity_2.bottom = entity_1.top
                print(f"Platform+Object, Platform: {entity_1.size}")
                print(f"Platform+Object, Object: {entity_2.size}")
                self.wall_list.append(entity_1)
                self.wall_list.append(entity_2)
            
    def setup(self):
        """Set up the game here. Call this function to restart the game."""
        pass

    def on_draw(self):
        """Render the screen."""

        # Clear the screen to the background color
        self.clear()
        self.wall_list.draw()
        #self.wall_list.draw_hit_boxes()
        #self.player_sprite.draw_hit_box()
        # Draw our sprites
        #arcade.draw_sprite(self.player_sprite)

def main():
    """Main function"""
    window = GameView()
    window.setup()
    try: 
        arcade.run()        
    except KeyboardInterrupt:
        print("\nGame closed via keyboard interrupt")
    finally:
        arcade.exit()

if __name__ == "__main__":
    main()