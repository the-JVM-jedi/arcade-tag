import arcade
from settings import CMD_LEFT, CMD_RIGHT, CMD_UP, CMD_STOP

class KeyboardController:
    def __init__(self, key_map):
        self.key_map = key_map

    def handle_press(self, key):
        return self.key_map.get(key)

    def handle_release(self, key):
        if key in [arcade.key.A, arcade.key.D, arcade.key.LEFT, arcade.key.RIGHT]:
            return CMD_STOP
        return None