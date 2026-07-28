import gymnasium as gym
from gymnasium import spaces
import numpy as np
import random
import math

class AlienInvasionEnv(gym.Env):
    """
    A custom Gymnasium environment representing the duel between an alien and the player ship.
    State space: [PlayerX, AlienX, AlienY, DistanceX, DistanceY, AlienHealth, PlayerHealth]
    Action space:
        0: Move Left
        1: Move Right
        2: Shoot bullet
        3: Wait (Do nothing)
        4: Hide / Retreat (Move up)
    """
    metadata = {"render_modes": ["human"]}

    def __init__(self):
        super().__init__()
        
        # Screen dimensions simulated
        self.screen_width = 1200
        self.screen_height = 800
        
        # Action space: 5 actions
        self.action_space = spaces.Discrete(5)
        
        # Observation space: 7 values normalized or boxed
        # [PlayerX, AlienX, AlienY, DistanceX, DistanceY, AlienHealth, PlayerHealth]
        self.observation_space = spaces.Box(
            low=np.array([0, 0, 0, -1200, -800, 0, 0], dtype=np.float32),
            high=np.array([1200, 1200, 800, 1200, 800, 10, 3], dtype=np.float32),
            dtype=np.float32
        )
        
        self.reset()

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        
        # Initialize positions
        self.player_x = 600.0
        self.alien_x = random.uniform(100.0, 1100.0)
        self.alien_y = 100.0
        
        self.alien_health = 1
        self.player_health = 3
        
        self.alien_bullets = []
        self.player_bullets = []
        
        self.step_count = 0
        self.max_steps = 1000
        
        # Reaction timers
        self.start_ticks = 0
        
        return self._get_obs(), {}

    def _get_obs(self):
        dx = self.player_x - self.alien_x
        dy = 750.0 - self.alien_y  # Player Y is constant at bottom
        
        return np.array([
            self.player_x,
            self.alien_x,
            self.alien_y,
            dx,
            dy,
            float(self.alien_health),
            float(self.player_health)
        ], dtype=np.float32)

    def step(self, action):
        self.step_count += 1
        reward = 0.0
        terminated = False
        truncated = False
        
        # Simulated player script: simple keyboard-like drifting left/right to mock a real player
        # The player moves towards the alien horizontally to shoot it
        if self.player_x < self.alien_x:
            self.player_x += min(4.0, self.alien_x - self.player_x)
        else:
            self.player_x -= min(4.0, self.player_x - self.alien_x)
            
        # Simulated player shooting randomly
        if random.random() < 0.02:
            self.player_bullets.append([self.player_x, 750.0])

        # Apply alien actions
        speed = 5.0
        if action == 0:  # Move Left
            self.alien_x = max(50.0, self.alien_x - speed)
        elif action == 1:  # Move Right
            self.alien_x = min(1150.0, self.alien_x + speed)
        elif action == 2:  # Shoot
            self.alien_bullets.append([self.alien_x, self.alien_y])
        elif action == 4:  # Retreat / Hide
            self.alien_y = max(50.0, self.alien_y - speed * 0.8)
        # Action 3: Wait does nothing

        # Update bullets
        # 1. Alien bullets move down
        for b in self.alien_bullets[:]:
            b[1] += 8.0
            # Check collision with player
            if abs(b[0] - self.player_x) < 40.0 and abs(b[1] - 750.0) < 30.0:
                self.player_health -= 1
                reward += 10.0  # +10 Hit player
                self.alien_bullets.remove(b)
            elif b[1] > 800.0:
                self.alien_bullets.remove(b)
                
        # 2. Player bullets move up
        for pb in self.player_bullets[:]:
            pb[1] -= 10.0
            # Check collision with alien
            if abs(pb[0] - self.alien_x) < 40.0 and abs(pb[1] - self.alien_y) < 30.0:
                self.alien_health -= 1
                reward -= 5.0  # -5 Get hit
                self.player_bullets.remove(pb)
                terminated = True  # Alien dies
            elif pb[1] < 0.0:
                self.player_bullets.remove(pb)

        # Survival reward
        reward += 0.2  # Small positive reward for staying alive
        
        # Check termination conditions
        if self.player_health <= 0:
            reward += 20.0  # +20 Survive and defeat player
            terminated = True
            
        if self.step_count >= self.max_steps:
            truncated = True

        info = {}
        return self._get_obs(), reward, terminated, truncated, info

    def render(self):
        pass
