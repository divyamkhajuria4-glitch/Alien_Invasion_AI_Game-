import time

class GameStats():
    """Track statistics for alien invasion"""
    def __init__(self, ai_settings):  
        """Track statistics for Alien invasion"""  
        self.ai_settings = ai_settings
        self.reset_stats()
        
        # start alien Invasion in an inactive state to show Play button
        self.game_active = False
        self.game_paused = False
        self.high_score = 0
        self.profiles = {}  # Store profile stats
        
    def reset_stats(self):
        """Initialize statistics that can change during the game""" 
        self.ships_left = self.ai_settings.ship_limit
        self.score = 0
        self.level = 1
        
        # Dynamic Difficulty inputs
        self.kills = 0
        self.bullets_fired = 0
        self.bullets_hit = 0
        self.start_time = time.time()
        self.total_time_alive = 0.0
        self.reaction_times = []  # Reaction speeds for alien kills
        self.difficulty_factor = 1.0
        
        # Achievements
        self.achievements_unlocked = []
        
        # Combo System
        self.combo_count = 0
        self.last_kill_time = 0
        
        # Screen Shake
        self.shake_intensity = 0.0
        self.shake_decay = 0.85
        self.shake_offset_x = 0
        self.shake_offset_y = 0
        
        # Power-ups status (maps type string -> expiration tick)
        self.active_powerups = {
            'shield_active': 0,
            'triple_shot': 0,
            'slow_motion': 0
        }

        
    def get_accuracy(self):
        """Return player's bullet accuracy as a float from 0.0 to 1.0."""
        if self.bullets_fired == 0:
            return 0.0
        return self.bullets_hit / self.bullets_fired

    def get_survival_time(self):
        """Return total elapsed survival time in seconds."""
        if self.game_active and not self.game_paused:
            return time.time() - self.start_time + self.total_time_alive
        return self.total_time_alive

    def get_average_reaction_speed(self):
        """Return average reaction speed in seconds. If empty, return default 1.0."""
        if not self.reaction_times:
            return 1.0
        return sum(self.reaction_times) / len(self.reaction_times)

    def calculate_difficulty(self):
        """
        difficulty = (kills*0.3) + (accuracy*0.4) + (time_alive*0.3)
        Returns a scaling factor normalized to range [0.5, 3.0]
        """
        kills_factor = self.kills * 0.3
        accuracy_factor = self.get_accuracy() * 0.4
        time_factor = (self.get_survival_time() / 60.0) * 0.3  # Survival time in minutes
        
        raw_difficulty = kills_factor + accuracy_factor + time_factor
        # Scale raw difficulty into a reasonable multiplier (e.g. 1.0 + raw/20.0)
        self.difficulty_factor = max(0.5, min(3.0, 1.0 + raw_difficulty / 15.0))
        return self.difficulty_factor