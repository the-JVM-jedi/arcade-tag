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
        
        # Debugging
        self.debug_mode = True # Set to False to disable prints
        self.state_msg = "IDLE"

    def get_command(self, delta_time):
        self.logic_timer += delta_time
        if self.jump_cooldown > 0: self.jump_cooldown -= delta_time
        if self.bypass_timer > 0: self.bypass_timer -= delta_time
        
        # 1. Escape Maneuver (Hard reset if physically stuck)
        if self.escape_timer > 0:
            self.state_msg = "ESCAPING"
            self.escape_timer -= delta_time
            if self.jump_cooldown <= 0:
                self.jump_cooldown = AI_JUMP_COOLDOWN_TIME
                return CMD_UP
            return self.escape_cmd

        # 2. Logic Sync (Reaction Time)
        if self.logic_timer < AI_REACTION_TIME:
            return self.current_cmd
        
        # 3. Stuck Detection (Physical Check)
        actual_displacement = abs(self.p.center_x - self.last_x)
        self.last_x = self.p.center_x 
        
        # If we are trying to move but not going anywhere
        if actual_displacement < AI_STUCK_DISPLACEMENT_LIMIT and self.current_cmd != CMD_STOP:
            self.stuck_timer += self.logic_timer
        else:
            self.stuck_timer = 0

        if self.stuck_timer > AI_STUCK_TIME_LIMIT:
            self._debug_print("STUCK DETECTED - Triggering Escape")
            self.stuck_timer = 0
            self.escape_timer = AI_ESCAPE_TIME_LIMIT
            # Move away from center if stuck
            self.escape_cmd = CMD_LEFT if self.p.center_x > (SCREEN_WIDTH / 2) else CMD_RIGHT
            return CMD_UP 

        self.logic_timer = 0 

        # 4. Core Logic
        dist_x = self.target.center_x - self.p.center_x
        dist_y = self.target.center_y - self.p.center_y
        abs_dist = (dist_x**2 + dist_y**2)**0.5

        if self.p.is_it:
            self._execute_hunter_logic(dist_x, dist_y)
        else:
            self._execute_ghost_logic(dist_x, dist_y, abs_dist)

        return self.current_cmd

    def _execute_hunter_logic(self, dx, dy):
        """Logic for a proactive hunter that can climb UP and drop DOWN."""
        
        # 1. Detection: Is there a wall right in front?
        wall_dist = 20
        check_dir = 1 if dx > 0 else -1
        is_blocked_horizontally = self.world_coords.get_entity_at_pixel(
            self.p.center_x + (check_dir * wall_dist), 
            self.p.center_y
        ) > 0

        # 2. Detection: Is there a ceiling above?
        is_blocked_above = self.world_coords.get_entity_at_pixel(
            self.p.center_x, 
            self.p.center_y + AI_CEILING_DETECTION_DIST
        ) > 0

        # PERSISTENCE: If in a bypass/dive maneuver, keep going
        if self.bypass_timer > 0:
            # If we were climbing, keep jumping. If we were diving, just walk.
            if dy > 0: 
                self.state_msg = "CLIMBING (Bypass)"
                self._try_jump()
            else:
                self.state_msg = "DIVING (Bypass)"
            return 

        # --- CASE A: TARGET IS ABOVE ---
        if dy > AI_JUMP_GAP_HEIGHT:
            if is_blocked_above or abs(dx) < AI_ALIGN_GAP_WIDTH:
                self.state_msg = "SEARCHING FOR GAP (UP)"
                self.current_cmd = self._find_nearest_climb_point(dx)
                self.bypass_timer = 0.6 
                self._try_jump()
            else:
                self.state_msg = "CHASING (UP)"
                self.current_cmd = CMD_RIGHT if dx > 0 else CMD_LEFT
                self._try_jump()

        # --- CASE B: TARGET IS BELOW (The issue you're having) ---
        elif dy < -AI_JUMP_GAP_HEIGHT:
            # If we are directly above the player, we MUST find an edge to drop off
            if abs(dx) < AI_ALIGN_GAP_WIDTH:
                self.state_msg = "SEARCHING FOR EDGE (DOWN)"
                self.current_cmd = self._find_nearest_drop_point()
                self.bypass_timer = 0.5 # Commit to walking off the edge
            else:
                self.state_msg = "CHASING (DROPPING)"
                self.current_cmd = CMD_RIGHT if dx > 0 else CMD_LEFT

        # --- CASE C: TARGET IS ON SAME LEVEL ---
        else:
            if abs(dx) < AI_ALIGN_GAP_WIDTH:
                self.state_msg = "STALKING"
                self.current_cmd = CMD_STOP
            else:
                self.state_msg = "CHASING (LEVEL)"
                self.current_cmd = CMD_RIGHT if dx > 0 else CMD_LEFT
            
            if is_blocked_horizontally:
                self._try_jump()

        self._debug_print(f"State: {self.state_msg} | DX: {int(dx)} | DY: {int(dy)}")

    def _find_nearest_drop_point(self):
        """
        Scans the platform the AI is currently standing on to find the 
        nearest left or right edge to fall off.
        """
        grid_x = int(self.p.center_x // GRID_UNIT_SIZE)
        grid_y = int((self.p.center_y - 10) // GRID_UNIT_SIZE) # Tile beneath feet
        
        # Scan left and right simultaneously to find the closest hole
        for offset in range(1, AI_EDGE_FINDER_RANGE + 5):
            # Check right
            check_x_right = (grid_x + offset) * GRID_UNIT_SIZE
            if self.world_coords.get_entity_at_pixel(check_x_right, grid_y * GRID_UNIT_SIZE) == 0:
                return CMD_RIGHT
            
            # Check left
            check_x_left = (grid_x - offset) * GRID_UNIT_SIZE
            if self.world_coords.get_entity_at_pixel(check_x_left, grid_y * GRID_UNIT_SIZE) == 0:
                return CMD_LEFT
        
        # If no edge found in range, move toward screen center to find open space
        return CMD_LEFT if self.p.center_x > (SCREEN_WIDTH / 2) else CMD_RIGHT

    def _find_nearest_climb_point(self, dx):
        """Finds the nearest gap in the ceiling to go through."""
        grid_x = int(self.p.center_x // GRID_UNIT_SIZE)
        grid_y = int((self.p.center_y + AI_CEILING_DETECTION_DIST) // GRID_UNIT_SIZE)
        search_dir = 1 if dx >= 0 else -1

        for offset in range(1, AI_EDGE_FINDER_RANGE + 2):
            check_x = (grid_x + (offset * search_dir)) * GRID_UNIT_SIZE
            if self.world_coords.get_entity_at_pixel(check_x, grid_y * GRID_UNIT_SIZE) == 0:
                return CMD_RIGHT if search_dir > 0 else CMD_LEFT
            
            check_x = (grid_x - (offset * search_dir)) * GRID_UNIT_SIZE
            if self.world_coords.get_entity_at_pixel(check_x, grid_y * GRID_UNIT_SIZE) == 0:
                return CMD_LEFT if search_dir > 0 else CMD_RIGHT
        return CMD_LEFT if self.p.center_x > (SCREEN_WIDTH / 2) else CMD_RIGHT

    def _execute_ghost_logic(self, dx, dy, abs_dist):
        if abs_dist < AI_FEAR_RADIUS:
            self.state_msg = "FLEEING"
            self.current_cmd = CMD_LEFT if dx > 0 else CMD_RIGHT
            # Small jump to clear obstacles while running
            if self.p.center_y < AI_STALL_HEIGHT: self._try_jump()
        else:
            self.state_msg = "COLLECTING"
            self.current_cmd = self._get_resource_target()
        
        self._debug_print(f"State: {self.state_msg} | Dist: {int(abs_dist)}")

    def _get_resource_target(self):
        active_coins = [c for c in self.coin_list if c.visible]
        if not active_coins:
            return CMD_RIGHT if self.p.center_x < (SCREEN_WIDTH / 2) else CMD_LEFT
        best_coin = min(active_coins, key=lambda c: (abs(c.center_x - self.p.center_x)) - (abs(c.center_x - self.target.center_x) * AI_COIN_RISK_MODIFIER))
        return CMD_RIGHT if (best_coin.center_x - self.p.center_x) > 0 else CMD_LEFT

    def _try_jump(self):
        if self.jump_cooldown <= 0:
            self.current_cmd = CMD_UP
            self.jump_cooldown = AI_JUMP_COOLDOWN_TIME

    def _debug_print(self, msg):
        if self.debug_mode:
            print(f"[AI Debug] {msg}")