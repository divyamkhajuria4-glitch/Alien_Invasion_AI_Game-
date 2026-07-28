import pygame
from pygame.sprite import Sprite
class Bullet(Sprite):
    """ A class to manage bullets fired from the ship, supporting horizontal angle spread. """
    def __init__(self, ai_settings, screen, ship, speed_x=0.0):
        """Create a bullet object at the ship's current position."""
        super().__init__()
        self.screen = screen
        self.rect = pygame.Rect(0, 0, ai_settings.bullet_width, ai_settings.bullet_height)
        self.rect.centerx = ship.rect.centerx
        self.rect.top = ship.rect.top

        ## Store the bullets positions
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.color = ai_settings.bullet_color
        self.speed_factor = ai_settings.bullet_speed_factor
        self.speed_x = speed_x
        
    def update(self):
        """Move the bullet up the screen, applying horizontal drift."""
        self.y -= self.speed_factor
        self.x += self.speed_x
        self.rect.y = int(self.y)
        self.rect.x = int(self.x)
        
    def draw_bullet(self):
        """Draw the bullet to the screen."""
        pygame.draw.rect(self.screen, self.color, self.rect)