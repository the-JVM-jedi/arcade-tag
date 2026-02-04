import random
from settings import *


class AIController:
    def __init__(self, controlled_player, opponent, coin_list, world_coords):
        self.p = controlled_player
        self.target = opponent
        self.coin_list = coin_list
        self.world_coords = world_coords

        self.current_cmd = CMD_STOP
        self.logic_timer = 0
        self.jump_cooldown = 0

        # Stuck & Bypass Management
        self.last_x = self.p.center_x
        self.stuck_timer = 0
        self.escape_timer = 0
        self.escape_cmd = CMD_STOP
        self.bypass_timer = 0

    def get_command(self, delta_time):
        self.logic_timer += delta_time
        if self.jump_cooldown > 0:
            self.jump_cooldown -= delta_time
        if self.bypass_timer > 0:
            self.bypass_timer -= delta_time

        if self.escape_timer > 0:
            self.escape_timer -= delta_time
            if self.jump_cooldown <= 0:
                self.jump_cooldown = AI_JUMP_COOLDOWN_TIME
                return CMD_UP
            return self.escape_cmd

        if self.logic_timer < AI_REACTION_TIME:
            return self.current_cmd

        actual_displacement = abs(self.p.center_x - self.last_x)
        self.last_x = self.p.center_x

        if (
            actual_displacement < AI_STUCK_DISPLACEMENT_LIMIT
            and self.current_cmd != CMD_STOP
        ):
            self.stuck_timer += self.logic_timer
        else:
            self.stuck_timer = 0

        if self.stuck_timer > AI_STUCK_TIME_LIMIT:
            self.stuck_timer = 0
            self.escape_timer = AI_ESCAPE_TIME_LIMIT
            self.escape_cmd = (
                CMD_LEFT if self.p.center_x > (SCREEN_WIDTH / 2) else CMD_RIGHT
            )
            return CMD_UP

        self.logic_timer = 0

        dist_x = self.target.center_x - self.p.center_x
        dist_y = self.target.center_y - self.p.center_y
        abs_dist = (dist_x**2 + dist_y**2) ** 0.5

        if self.p.is_it:
            self._execute_hunter_logic(dist_x, dist_y)
        else:
            self._execute_ghost_logic(dist_x, dist_y, abs_dist)

        return self.current_cmd

    def _execute_hunter_logic(self, dx, dy):
        wall_dist = 25
        check_dir = 1 if dx > 0 else -1

        # Check for horizontal obstruction
        is_blocked_horizontally = (
            self.world_coords.get_entity_at_pixel(
                self.p.center_x + (check_dir * wall_dist), self.p.center_y
            )
            > 0
        )

        # Check for ceiling directly above
        is_blocked_above = (
            self.world_coords.get_entity_at_pixel(
                self.p.center_x, self.p.center_y + AI_CEILING_DETECTION_DIST
            )
            > 0
        )

        if self.bypass_timer > 0:
            if dy > 0:
                self._try_jump()
            return

        # CASE A: TARGET IS ABOVE (Improved Climbing)
        if dy > AI_JUMP_GAP_HEIGHT:
            if is_blocked_above or abs(dx) < AI_ALIGN_GAP_WIDTH:
                # Find the nearest hole/edge. We use a wide scan for 20-col maps.
                self.current_cmd = self._find_nearest_climb_point(dx)
                self.bypass_timer = (
                    0.7  # Slightly longer to ensure we clear the platform
                )
                self._try_jump()
            else:
                self.current_cmd = CMD_RIGHT if dx > 0 else CMD_LEFT
                self._try_jump()

        # CASE B: TARGET IS BELOW
        elif dy < -AI_JUMP_GAP_HEIGHT:
            if abs(dx) < AI_ALIGN_GAP_WIDTH:
                self.current_cmd = self._find_nearest_drop_point()
                self.bypass_timer = 0.5
            else:
                self.current_cmd = CMD_RIGHT if dx > 0 else CMD_LEFT

        # CASE C: TARGET IS ON SAME LEVEL
        else:
            if abs(dx) < AI_ALIGN_GAP_WIDTH:
                self.current_cmd = CMD_STOP
            else:
                self.current_cmd = CMD_RIGHT if dx > 0 else CMD_LEFT

            if is_blocked_horizontally:
                self._try_jump()

    def _find_nearest_climb_point(self, dx):
        """Precision tile-center scanning for the 20-column world."""
        grid_x = int(self.p.center_x // GRID_UNIT_SIZE)
        grid_y = int((self.p.center_y + AI_CEILING_DETECTION_DIST) // GRID_UNIT_SIZE)

        # Priority direction: side the target is on
        search_dir = 1 if dx >= 0 else -1

        # Scan further for wide maps (up to 12 tiles away)
        for offset in range(1, 12):
            # Check tiles in priority direction
            check_x = (grid_x + (offset * search_dir)) * GRID_UNIT_SIZE + (
                GRID_UNIT_SIZE // 2
            )
            if (
                self.world_coords.get_entity_at_pixel(
                    check_x, (grid_y * GRID_UNIT_SIZE) + 10
                )
                == 0
            ):
                return CMD_RIGHT if search_dir > 0 else CMD_LEFT

            # Check tiles in opposite direction
            check_x = (grid_x - (offset * search_dir)) * GRID_UNIT_SIZE + (
                GRID_UNIT_SIZE // 2
            )
            if (
                self.world_coords.get_entity_at_pixel(
                    check_x, (grid_y * GRID_UNIT_SIZE) + 10
                )
                == 0
            ):
                return CMD_LEFT if search_dir > 0 else CMD_RIGHT

        return CMD_LEFT if self.p.center_x > (SCREEN_WIDTH / 2) else CMD_RIGHT

    def _find_nearest_drop_point(self):
        grid_x = int(self.p.center_x // GRID_UNIT_SIZE)
        grid_y = int((self.p.center_y - 10) // GRID_UNIT_SIZE)

        for offset in range(1, 10):
            check_x_right = (grid_x + offset) * GRID_UNIT_SIZE + (GRID_UNIT_SIZE // 2)
            if (
                self.world_coords.get_entity_at_pixel(
                    check_x_right, grid_y * GRID_UNIT_SIZE
                )
                == 0
            ):
                return CMD_RIGHT

            check_x_left = (grid_x - offset) * GRID_UNIT_SIZE + (GRID_UNIT_SIZE // 2)
            if (
                self.world_coords.get_entity_at_pixel(
                    check_x_left, grid_y * GRID_UNIT_SIZE
                )
                == 0
            ):
                return CMD_LEFT

        return CMD_LEFT if self.p.center_x > (SCREEN_WIDTH / 2) else CMD_RIGHT

    def _execute_ghost_logic(self, dx, dy, abs_dist):
        if abs_dist < AI_FEAR_RADIUS:
            self.current_cmd = CMD_LEFT if dx > 0 else CMD_RIGHT
            if self.p.center_y < AI_STALL_HEIGHT:
                self._try_jump()
        else:
            self.current_cmd = self._get_resource_target()

    def _get_resource_target(self):
        active_coins = [c for c in self.coin_list if c.visible]
        if not active_coins:
            return CMD_RIGHT if self.p.center_x < (SCREEN_WIDTH / 2) else CMD_LEFT
        best_coin = min(
            active_coins,
            key=lambda c: (abs(c.center_x - self.p.center_x))
            - (abs(c.center_x - self.target.center_x) * AI_COIN_RISK_MODIFIER),
        )
        return CMD_RIGHT if (best_coin.center_x - self.p.center_x) > 0 else CMD_LEFT

    def _try_jump(self):
        if self.jump_cooldown <= 0:
            self.current_cmd = CMD_UP
            self.jump_cooldown = AI_JUMP_COOLDOWN_TIME
