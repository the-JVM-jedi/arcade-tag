import arcade
from settings import *
from world import WorldCoordinates, CoinService, PLATFORM, OBSTACLE, PLATFORM_OBJECT
from input_handler import KeyboardController
from ai_module import AIController


class Player(arcade.Sprite):
    def __init__(self, name, asset_path):
        super().__init__()
        self.name, self.is_it, self.coins, self.speed_boost_timer = name, False, 0, 0
        self.scale = SPRITE_SCALING

        self.idle_texture = arcade.load_texture(f"{asset_path}_idle.png")
        self.jump_texture = arcade.load_texture(f"{asset_path}_jump.png")

        self.walk_textures = []
        for i in range(WALK_FRAME_COUNT):
            texture = arcade.load_texture(f"{asset_path}_walk{i}.png")
            self.walk_textures.append(texture)

        self.texture, self.cur_texture_frame = self.idle_texture, 0

    def execute_command(self, cmd, physics_engine):
        speed = BOOST_SPEED if self.speed_boost_timer > 0 else MOVE_SPEED
        if cmd == CMD_LEFT:
            self.change_x = -speed
        elif cmd == CMD_RIGHT:
            self.change_x = speed
        elif cmd == CMD_STOP:
            self.change_x = 0
        elif cmd == CMD_UP and physics_engine.can_jump():
            self.change_y = JUMP_SPEED

    def update_animation(self, delta_time: float = 1 / 60):
        # 1. Jumping Animation
        if abs(self.change_y) > 0.1:
            self.texture = self.jump_texture
            return

        # 2. Walking Animation (Supports N frames)
        if abs(self.change_x) > 0.1:
            self.cur_texture_frame += 1
            frame = (self.cur_texture_frame // ANIMATION_SPEED_DIVISOR) % len(
                self.walk_textures
            )
            self.texture = self.walk_textures[frame]
        else:
            # 3. Idle Animation
            self.texture = self.idle_texture


class MenuView(arcade.View):
    def __init__(self):
        super().__init__()
        self.selected_map = 0
        self.is_ai_mode = True

    def on_show_view(self):
        arcade.set_background_color(arcade.color.CORNFLOWER_BLUE)

    def on_draw(self):
        self.clear()
        arcade.draw_text(
            "ULTIMATE TAG",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT - 100,
            arcade.color.WHITE,
            50,
            anchor_x="center",
            bold=True,
        )

        mode_text = (
            "MODE: P1 vs ROBOT (AI)" if self.is_ai_mode else "MODE: P1 vs P2 (Local)"
        )
        arcade.draw_text(
            mode_text,
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 + 50,
            arcade.color.YELLOW,
            22,
            anchor_x="center",
        )
        arcade.draw_text(
            f"MAP: {self.selected_map + 1}",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2,
            arcade.color.WHITE,
            20,
            anchor_x="center",
        )

        arcade.draw_text(
            "Press M: Change Map | O: Change Mode",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 - 100,
            arcade.color.LIGHT_GRAY,
            15,
            anchor_x="center",
        )
        arcade.draw_text(
            "CLICK TO START",
            SCREEN_WIDTH / 2,
            100,
            arcade.color.WHITE,
            30,
            anchor_x="center",
            bold=True,
        )

    def on_key_press(self, key, modifiers):
        if key == arcade.key.M:
            from world import MAPS

            self.selected_map = (self.selected_map + 1) % len(MAPS)
        elif key == arcade.key.O:
            self.is_ai_mode = not self.is_ai_mode

    def on_mouse_press(self, x, y, button, modifiers):
        gv = GameView(self.selected_map, self.is_ai_mode)
        gv.setup()
        self.window.show_view(gv)


class GameView(arcade.View):
    def __init__(self, map_index, is_ai_mode):
        super().__init__()
        self.world = WorldCoordinates(map_index)
        self.wall_list, self.coin_list = (
            arcade.SpriteList(use_spatial_hash=True),
            arcade.SpriteList(),
        )

        # Assign distinct skins: Adventurer for P1, Robot for P2/CPU
        self.player1 = Player("P1", PATH_P1)
        self.player2 = Player("CPU" if is_ai_mode else "P2", PATH_CPU)

        self.tag_timer, self.tag_cooldown = TAG_TIMER_START, 0
        self.is_ai_mode = is_ai_mode

        self.p1_control = KeyboardController(
            {arcade.key.W: CMD_UP, arcade.key.A: CMD_LEFT, arcade.key.D: CMD_RIGHT}
        )
        if is_ai_mode:
            self.p2_control = AIController(
                self.player2, self.player1, self.coin_list, self.world
            )
        else:
            self.p2_control = KeyboardController(
                {
                    arcade.key.UP: CMD_UP,
                    arcade.key.LEFT: CMD_LEFT,
                    arcade.key.RIGHT: CMD_RIGHT,
                }
            )

    def setup(self):
        for pos, ent in self.world.coordinate_object_dict.items():
            cx, cy = pos[0] + GRID_UNIT_SIZE // 2, pos[1] + GRID_UNIT_SIZE // 2
            if ent in [PLATFORM, PLATFORM_OBJECT]:
                s = arcade.Sprite(PATH_PLATFORM, TILE_SCALING)
                s.position = (cx, cy)
                self.wall_list.append(s)
            if ent in [OBSTACLE, PLATFORM_OBJECT]:
                s = arcade.Sprite(PATH_OBSTACLE, TILE_SCALING)
                s.position = (
                    cx,
                    cy + (GRID_UNIT_SIZE // 2 if ent == PLATFORM_OBJECT else 0),
                )
                self.wall_list.append(s)

        for _ in range(12):
            c = arcade.Sprite(PATH_COIN, 0.5)
            c.visible = False
            self.coin_list.append(c)
        self.coin_service = CoinService(self.world)
        self.coin_service.refresh_coins(self.coin_list)

        self.phys1 = arcade.PhysicsEnginePlatformer(
            self.player1, gravity_constant=GRAVITY, walls=self.wall_list
        )
        self.phys2 = arcade.PhysicsEnginePlatformer(
            self.player2, gravity_constant=GRAVITY, walls=self.wall_list
        )
        self.player1.position, self.player2.position = (80, 200), (
            SCREEN_WIDTH - 80,
            200,
        )
        self.player2.is_it = True

    def on_update(self, dt):
        self.phys1.update()
        self.phys2.update()

        for p in [self.player1, self.player2]:
            if p.left < 0:
                p.left = 0
            if p.right > SCREEN_WIDTH:
                p.right = SCREEN_WIDTH
            if p.bottom < 0:
                p.bottom = 0
            if p.top > SCREEN_HEIGHT - UI_BANNER_HEIGHT:
                p.top = SCREEN_HEIGHT - UI_BANNER_HEIGHT
                p.change_y = 0

        self.player1.update_animation(dt)
        self.player2.update_animation(dt)

        if self.is_ai_mode:
            self.player2.execute_command(self.p2_control.get_command(dt), self.phys2)

        self.tag_timer -= dt
        if self.tag_cooldown > 0:
            self.tag_cooldown -= dt
        if self.tag_timer <= 0:
            winner = self.player2 if self.player1.is_it else self.player1
            self.window.show_view(GameOverView(winner.name))

        if (
            arcade.check_for_collision(self.player1, self.player2)
            and self.tag_cooldown <= 0
        ):
            self.player1.is_it, self.player2.is_it = (
                not self.player1.is_it,
                not self.player2.is_it,
            )
            self.tag_timer, self.tag_cooldown = TAG_TIMER_START, TAG_COOLDOWN

        self.coin_service.refresh_coins(self.coin_list)
        for p in [self.player1, self.player2]:
            if p.speed_boost_timer > 0:
                p.speed_boost_timer -= dt
            for c in arcade.check_for_collision_with_list(p, self.coin_list):
                if c.visible:
                    c.visible = False
                    p.coins += 1
                    if p.coins >= COIN_THRESHOLD:
                        p.coins, p.speed_boost_timer = 0, 5.0

    def on_draw(self):
        self.clear()
        self.wall_list.draw()
        self.coin_list.draw()
        arcade.draw_sprite(self.player1)
        arcade.draw_sprite(self.player2)
        self._draw_ui()

    def _draw_ui(self):
        for i, p in enumerate([self.player1, self.player2]):
            x = 20 if i == 0 else SCREEN_WIDTH - 220
            color = arcade.color.RED if p.is_it else arcade.color.GREEN
            arcade.draw_lrbt_rectangle_filled(
                x, x + 200, SCREEN_HEIGHT - 70, SCREEN_HEIGHT - 10, color
            )
            arcade.draw_text(
                f"{p.name}: {p.coins}c",
                x + 10,
                SCREEN_HEIGHT - 40,
                arcade.color.BLACK,
                11,
                bold=True,
            )
            arcade.draw_text(
                "IT!" if p.is_it else "SAFE",
                x + 10,
                SCREEN_HEIGHT - 60,
                arcade.color.BLACK,
                13,
                bold=True,
            )
        arcade.draw_text(
            f"TIME: {int(self.tag_timer)}",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT - 45,
            arcade.color.WHITE,
            18,
            anchor_x="center",
        )

    def on_key_press(self, key, _):
        cmd1 = self.p1_control.handle_press(key)
        if cmd1:
            self.player1.execute_command(cmd1, self.phys1)
        if not self.is_ai_mode:
            cmd2 = self.p2_control.handle_press(key)
            if cmd2:
                self.player2.execute_command(cmd2, self.phys2)

    def on_key_release(self, key, _):
        cmd1 = self.p1_control.handle_release(key)
        if cmd1:
            self.player1.execute_command(cmd1, self.phys1)
        if not self.is_ai_mode:
            cmd2 = self.p2_control.handle_release(key)
            if cmd2:
                self.player2.execute_command(cmd2, self.phys2)


class GameOverView(arcade.View):
    def __init__(self, winner):
        super().__init__()
        self.winner = winner

    def on_draw(self):
        self.clear()
        arcade.draw_text(
            f"WINNER: {self.winner}",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2,
            arcade.color.WHITE,
            40,
            anchor_x="center",
        )
        arcade.draw_text(
            "Click to Play Again",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 - 50,
            arcade.color.GRAY,
            15,
            anchor_x="center",
        )

    def on_mouse_press(self, x, y, button, modifiers):
        self.window.show_view(MenuView())


def main():
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    gv = MenuView()
    window.show_view(gv)
    arcade.run()


if __name__ == "__main__":
    main()
