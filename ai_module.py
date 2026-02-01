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
        
        # --- Displacement Tracking ---
        self.last_x = self.p.center_x
        self.stuck_timer = 0
        self.escape_timer = 0
        self.escape_cmd = CMD_STOP

    def get_command(self, delta_time):
        # 1. Timers
        self.logic_timer += delta_time
        if self.jump_cooldown > 0: self.jump_cooldown -= delta_time
        
        # 2. Forced Maneuver (Escape Mode)
        if self.escape_timer > 0:
            self.escape_timer -= delta_time
            if self.jump_cooldown <= 0:
                self.jump_cooldown = AI_JUMP_COOLDOWN_TIME
                return CMD_UP
            return self.escape_cmd

        # 3. Logic Sync Interval
        if self.logic_timer < AI_REACTION_TIME:
            return self.current_cmd
        
        # --- START STUCK DETECTION LOGIC ---
        
        # Calculate actual displacement since the last logic tick
        actual_displacement = abs(self.p.center_x - self.last_x)
        self.last_x = self.p.center_x # Update for next cycle
        
        # Check if we are trying to move but the world is stopping us
        if actual_displacement < AI_STUCK_DISPLACEMENT_LIMIT and self.current_cmd != CMD_STOP:
            self.stuck_timer += self.logic_timer # Use logic_timer to be precise
        else:
            self.stuck_timer = 0

        # Trigger Frustration Escape
        if self.stuck_timer > AI_STUCK_TIME_LIMIT:
            self.stuck_timer = 0
            self.escape_timer = AI_ESCAPE_TIME_LIMIT
            # Escape toward the center of the widescreen to find a new path
            self.escape_cmd = CMD_LEFT if self.p.center_x > (SCREEN_WIDTH / 2) else CMD_RIGHT
            return CMD_UP 

        # --- END STUCK DETECTION LOGIC ---

        self.logic_timer = 0 # Reset interval after logic runs

        # 4. Standard Behavioral Logic
        dist_x = self.target.center_x - self.p.center_x
        dist_y = self.target.center_y - self.p.center_y
        abs_dist = (dist_x**2 + dist_y**2)**0.5

        if self.p.is_it:
            self._execute_hunter_logic(dist_x, dist_y)
        else:
            self._execute_ghost_logic(dist_x, dist_y, abs_dist)

        return self.current_cmd

    def _execute_hunter_logic(self, dx, dy):
        """Logic for a smart, spatial-aware hunter."""
        
        # 1. CEILING DETECTION
        # Check the world grid directly above the AI's head
        is_blocked_above = self.world_coords.get_entity_at_pixel(
            self.p.center_x, 
            self.p.center_y + AI_CEILING_DETECTION_DIST
        ) > 0

        # 2. BYPASS LOGIC
        # If the player is above us but a platform is in the way...
        if is_blocked_above and dy > AI_JUMP_GAP_HEIGHT:
            # Instead of chasing DX, we find the nearest horizontal exit
            exit_dir = self._find_nearest_platform_edge()
            self.current_cmd = exit_dir
            # Don't jump yet! We are moving to the edge.
        else:
            # 3. NORMAL PURSUIT
            # Standard horizontal alignment
            if abs(dx) < AI_ALIGN_GAP_WIDTH and dy > AI_JUMP_GAP_HEIGHT:
                # If right under, jitter slightly to keep momentum
                self.current_cmd = CMD_RIGHT if self.p.center_x < (SCREEN_WIDTH / 2) else CMD_LEFT
            else:
                self.current_cmd = CMD_RIGHT if dx > 0 else CMD_LEFT
            
            # Jump logic
            if dy > AI_JUMP_GAP_HEIGHT:
                self._try_jump()

    def _find_nearest_platform_edge(self):
        """
        Scans left and right in the grid to find where the ceiling ends.
        Returns the command to reach that edge.
        """
        current_grid_x = int(self.p.center_x // GRID_UNIT_SIZE) + 1
        ceiling_grid_y = int((self.p.center_y + AI_CEILING_DETECTION_DIST) // GRID_UNIT_SIZE) + 1

        # Scan outward from our current X position
        for offset in range(1, AI_EDGE_FINDER_RANGE + 1):
            # Check Left
            if self.world_coords.get_entity_at_pixel((current_grid_x - offset) * GRID_UNIT_SIZE, 
                                                    ceiling_grid_y * GRID_UNIT_SIZE) == 0:
                return CMD_LEFT
            # Check Right
            if self.world_coords.get_entity_at_pixel((current_grid_x + offset) * GRID_UNIT_SIZE, 
                                                    ceiling_grid_y * GRID_UNIT_SIZE) == 0:
                return CMD_RIGHT
                
        # Default to moving toward the center of the screen if no edge found
        return CMD_LEFT if self.p.center_x > (SCREEN_WIDTH / 2) else CMD_RIGHT
    def _execute_ghost_logic(self, dx, dy, abs_dist):
        if abs_dist < AI_FEAR_RADIUS:
            self.current_cmd = CMD_LEFT if dx > 0 else CMD_RIGHT
            # Bound checks
            if self.p.left < AI_SCREEN_EDGE_MARGIN: self.current_cmd = CMD_RIGHT
            if self.p.right > SCREEN_WIDTH - AI_SCREEN_EDGE_MARGIN: self.current_cmd = CMD_LEFT
            
            if self.p.center_y < AI_STALL_HEIGHT:
                self._try_jump()
        else:
            self.current_cmd = self._get_resource_target()

    def _get_resource_target(self):
        active_coins = [c for c in self.coin_list if c.visible]
        if not active_coins:
            return CMD_RIGHT if self.p.center_x < (SCREEN_WIDTH / 2) else CMD_LEFT
        
        best_target = None
        highest_score = -99999
        for coin in active_coins:
            dist_to_ai = abs(coin.center_x - self.p.center_x)
            dist_to_opp = abs(coin.center_x - self.target.center_x)
            score = (AI_COIN_BASE_REWARD - dist_to_ai) + (dist_to_opp * AI_COIN_RISK_MODIFIER)
            if score > highest_score:
                highest_score, best_target = score, coin
        
        return CMD_RIGHT if (best_target.center_x - self.p.center_x) > 0 else CMD_LEFT

    def _try_jump(self):
        if self.jump_cooldown <= 0:
            self.current_cmd = CMD_UP
            self.jump_cooldown = AI_JUMP_COOLDOWN_TIME