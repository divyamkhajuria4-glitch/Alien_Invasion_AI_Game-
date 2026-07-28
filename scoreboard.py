import pygame.font
from pygame.sprite import Group
from ship import Ship

class Scoreboard():
    """A class to report scoring information with high-tech neon UI."""
    def __init__(self, ai_settings, screen, stats):
        self.screen = screen
        self.screen_rect = screen.get_rect()
        self.ai_settings = ai_settings
        self.stats = stats
        
        # Font settings for scoring information
        self.text_color = (255, 255, 255)  # Bright white text
        self.neon_cyan = (0, 255, 255)      # Cyan glow highlight
        self.neon_green = (50, 255, 50)     # Emerald difficulty highlight
        
        self.font = pygame.font.SysFont(None, 36)
        self.small_font = pygame.font.SysFont(None, 20)
        
        # Prepare the initial Score image 
        self.prep_score()
        self.prep_high_score()
        self.prep_level()
        self.prep_ships()
        
    def prep_level(self):
        """Turn the level into a rendered image."""
        level_str = f"WAVE {self.stats.level}"
        # Render transparently (no background parameter) to float over particle stars
        self.level_image = self.font.render(level_str, True, self.neon_cyan)

        # Position the level below the score.
        self.level_rect = self.level_image.get_rect()
        self.level_rect.right = self.score_rect.right
        self.level_rect.top = self.score_rect.bottom + 10  
        
    def prep_ships(self):
        """Show how many ships are left."""
        self.ships = Group()
        for ship_number in range(self.stats.ships_left):
            ship = Ship(self.ai_settings, self.screen)
            ship.rect.x = 10 + ship_number * (ship.rect.width + 5)
            ship.rect.y = 10
            # Scale down the mini status indicators a bit
            ship.image = pygame.transform.scale(ship.image, (30, 30))
            ship.rect = ship.image.get_rect()
            ship.rect.x = 10 + ship_number * 35
            ship.rect.y = 10
            self.ships.add(ship)      
            
    def prep_score(self):
        """Turn the score into a rendered image"""
        rounded_score = int(round(self.stats.score, -1))
        score_str = f"SCORE: {rounded_score:,}"
        self.score_image = self.font.render(score_str, True, self.text_color)
        
        # display the score at the top right of the screen.
        self.score_rect = self.score_image.get_rect()
        self.score_rect.right = self.screen_rect.right - 20
        self.score_rect.top = 20    
        
    def prep_high_score(self):
        """Turn the high score into a rendered image."""
        high_score = int(round(self.stats.high_score, -1))      
        high_score_str = f"HIGH: {high_score:,}"
        self.high_score_image = self.font.render(high_score_str, True, self.neon_cyan)

        # Center the high score at the top of the screen.
        self.high_score_rect = self.high_score_image.get_rect()
        self.high_score_rect.centerx = self.screen_rect.centerx
        self.high_score_rect.top = self.score_rect.top

    def show_score(self):
        """Draw score, level, lives, and dynamic difficulty debug overlays to the screen."""
        self.screen.blit(self.score_image, self.score_rect)  
        self.screen.blit(self.high_score_image, self.high_score_rect)
        self.screen.blit(self.level_image, self.level_rect)
        
        # Draw ships
        self.ships.draw(self.screen)    
        
        # Draw AI Dynamic Difficulty HUD Panel (Bottom Left)
        self.draw_difficulty_hud()

    def draw_difficulty_hud(self):
        """Draws real-time accuracy, reaction metrics, and dynamic difficulty multiplier."""
        panel_w, panel_h = 240, 115
        panel_x = 15
        panel_y = self.screen_rect.height - panel_h - 15
        
        # Draw translucent panel box
        s = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        s.fill((10, 15, 30, 180))  # Translucent dark tint
        pygame.draw.rect(s, self.neon_green, (0, 0, panel_w, panel_h), 1)  # Thin neon frame
        self.screen.blit(s, (panel_x, panel_y))
        
        # Calculate values
        acc = self.stats.get_accuracy() * 100
        survival = self.stats.get_survival_time()
        diff_factor = self.stats.calculate_difficulty()
        profile_name = self.ai_settings.current_profile
        
        # Render text lines
        texts = [
            f"PROFILE: {profile_name}",
            f"KILLS: {self.stats.kills}",
            f"ACCURACY: {acc:.1f}%",
            f"SURVIVAL: {survival:.1f}s",
            f"AI DIFFICULTY: {diff_factor:.2f}x"
        ]
        
        # Render and blit
        font_lang = self.ai_settings.texts[self.ai_settings.language]
        hud_title = self.small_font.render(font_lang.get("diff_label", "AI DIFFICULTY"), True, self.neon_green)
        self.screen.blit(hud_title, (panel_x + 10, panel_y + 8))
        
        y_offset = 28
        for t in texts:
            color = self.neon_green if "AI DIFFICULTY" in t else (200, 220, 240)
            txt_surf = self.small_font.render(t, True, color)
            self.screen.blit(txt_surf, (panel_x + 10, panel_y + y_offset))
            y_offset += 16