import random
import arcade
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

    def get_command(self, delta_time):
        self.logic_timer += delta_time
        if self.jump_cooldown > 0: self.jump_cooldown -= delta_time
        
        # Performance: Don't rethink every single frame, but react quickly
        if self.logic_timer < AI_REACTION_TIME:
            return self.current_cmd
        
        self.logic_timer = 0
        dist_x = self.target.center_x - self.p.center_x
        dist_y = self.target.center_y - self.p.center_y
        abs_dist = (dist_x**2 + dist_y**2)**0.5

        if self.p.is_it:
            # --- AGGRESSIVE HUNTER STATE ---
            # Direct pursuit with "stuck" detection
            self.current_cmd = CMD_RIGHT if dist_x > 0 else CMD_LEFT
            if dist_y > 40 or abs(self.p.change_x) < 0.2:
                self._try_jump()
        else:
            # --- ELUSIVE GHOST STATE ---
            if abs_dist < AI_FEAR_RADIUS:
                # 1. RUN AWAY: Move to the side furthest from the player
                # If player is on the right, move left, unless at a wall
                if dist_x > 0:
                    self.current_cmd = CMD_LEFT if self.p.left > 20 else CMD_UP
                else:
                    self.current_cmd = CMD_RIGHT if self.p.right < SCREEN_WIDTH - 20 else CMD_UP
                
                # 2. CLIMB: AI knows that being high up makes it harder to tag
                if self.p.center_y < AI_STALL_HEIGHT:
                    self._try_jump()
            else:
                # 3. GATHER: If safe, aggressively hunt coins to get speed boosts
                self.current_cmd = self._get_coin_logic()

        # Always jump if physically blocked
        if abs(self.p.change_x) < 0.1 and self.current_cmd != CMD_STOP:
            self._try_jump()

        return self.current_cmd

    def _get_coin_logic(self):
        """Finds the safest coin (one not too close to the player)."""
        active_coins = [c for c in self.coin_list if c.visible]
        if not active_coins:
            # If no coins, head to the highest platform available
            return CMD_RIGHT if self.p.center_x < SCREEN_WIDTH/2 else CMD_LEFT
        
        # Weigh coins by distance to AI vs distance to Player
        # We want a coin that is close to US but far from the TARGET
        best_coin = None
        best_score = -9999
        
        for c in active_coins:
            dist_to_ai = abs(c.center_x - self.p.center_x)
            dist_to_player = abs(c.center_x - self.target.center_x)
            # Score = Reward (proximity to AI) - Risk (proximity to Player)
            score = (1000 - dist_to_ai) + (dist_to_player * 0.5)
            
            if score > best_score:
                best_score = score
                best_coin = c
        
        if best_coin:
            return CMD_RIGHT if (best_coin.center_x - self.p.center_x) > 0 else CMD_LEFT
        return CMD_STOP

    def _try_jump(self):
        if self.jump_cooldown <= 0:
            self.current_cmd = CMD_UP
            self.jump_cooldown = AI_JUMP_DELAY