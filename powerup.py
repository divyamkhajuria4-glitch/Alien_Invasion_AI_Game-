import pygame
from pygame.sprite import Sprite
import random

class PowerUp(Sprite):
    """Represents a falling power-up item that grants player enhancements."""
    def __init__(self, ai_settings, screen, x, y):
        super().__init__()
        self.screen = screen
        self.ai_settings = ai_settings
        
        # Select power-up type randomly
        self.type = random.choice(['shield', 'triple_shot', 'slow_motion'])
        
        self.width = 30
        self.height = 30
        
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        self.y = float(self.rect.y)
        self.speed = ai_settings.powerup_speed
        
        self._draw_powerup()

    def _draw_powerup(self):
        """Draw custom futuristic vector icon for each power-up type."""
        self.image.fill((0, 0, 0, 0)) # transparent
        
        if self.type == 'shield':
            # Blue Shield Shield bubble icon
            pygame.draw.circle(self.image, (0, 150, 255), (15, 15), 13, 2)
            pygame.draw.polygon(self.image, (0, 150, 255), [(15, 6), (23, 11), (20, 21), (15, 25), (10, 21), (7, 11)])
        elif self.type == 'triple_shot':
            # Red Spread Arrows/triangles
            pygame.draw.polygon(self.image, (255, 50, 50), [(15, 4), (10, 14), (20, 14)]) # Center arrow
            pygame.draw.polygon(self.image, (255, 50, 50), [(5, 12), (0, 22), (10, 22)])  # Left arrow
            pygame.draw.polygon(self.image, (255, 50, 50), [(25, 12), (20, 22), (30, 22)]) # Right arrow
        elif self.type == 'slow_motion':
            # Yellow neon Clock/lightning icon
            pygame.draw.circle(self.image, (255, 215, 0), (15, 15), 12, 2)
            pygame.draw.line(self.image, (255, 215, 0), (15, 15), (15, 8), 2)  # Hand 1
            pygame.draw.line(self.image, (255, 215, 0), (15, 15), (20, 17), 2) # Hand 2

    def update(self):
        """Drift downward."""
        self.y += self.speed
        self.rect.y = int(self.y)
