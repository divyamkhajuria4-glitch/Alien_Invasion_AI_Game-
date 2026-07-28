import pygame
from pygame.sprite import Sprite

class Ship(Sprite):
    """A class to manage the player spaceship(s), supporting WASD and Arrow controllers."""

    def __init__(self, ai_settings, screen, player_num=1):
        """Initialize the ship, set starting position, and define player index."""
        super().__init__()    
        self.screen = screen
        self.ai_settings = ai_settings
        self.player_num = player_num

        # Load ship image
        try:
            self.image = pygame.image.load('images/ship.bmp')
            self.image = pygame.transform.scale(self.image, (60, 60))
            if self.player_num == 2:
                # Tint player 2 ship neon green/yellow
                self.image = self.tint_surface(self.image, (50, 255, 50))
        except Exception as e:
            # Fallback to programmatic spaceship vector drawing
            self.image = pygame.Surface((60, 60), pygame.SRCALPHA)
            color = (0, 200, 255) if self.player_num == 1 else (50, 255, 50)
            pygame.draw.polygon(self.image, color, [(30, 0), (60, 50), (45, 40), (15, 40), (0, 50)])
            pygame.draw.circle(self.image, (255, 255, 255), (30, 25), 6) # Cockpit
            
        self.rect = self.image.get_rect()
        self.screen_rect = screen.get_rect()

        # Start positions: offset slightly if local co-op is enabled
        self.center_ship()

        # Movement flags
        self.moving_right = False
        self.moving_left = False
        self.moving_up = False
        self.moving_down = False
        
        # Ship parameters
        self.shield_active = False
        self.shield_timer = 0

    def tint_surface(self, surface, color):
        """Tint image surface for player 2 representation."""
        tinted = surface.copy()
        color_surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        color_surf.fill((color[0], color[1], color[2], 255))
        tinted.blit(color_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        return tinted

    def update(self):
        """Update the ship's position based on movement flags and dynamic speeds."""
        # Adjust speed dynamically by difficulty
        speed = self.ai_settings.ship_speed_factor
        
        # Horizontal movement
        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.center_x += speed
        if self.moving_left and self.rect.left > 0:
            self.center_x -= speed
            
        # Vertical movement (allow small vertical range for advanced evasion)
        if self.moving_up and self.rect.top > self.screen_rect.height - 250:
            self.center_y -= speed
        if self.moving_down and self.rect.bottom < self.screen_rect.bottom:
            self.center_y += speed

        # Update rect coordinates
        self.rect.centerx = int(self.center_x)
        self.rect.centery = int(self.center_y)

    def center_ship(self):
        """Positions ship on screen bottom. Splitting offsets if cooperative mode."""
        self.center_y = float(self.screen_rect.bottom - 40)
        
        if self.ai_settings.local_coop:
            if self.player_num == 1:
                self.center_x = float(self.screen_rect.centerx - 120)
            else:
                self.center_x = float(self.screen_rect.centerx + 120)
        else:
            self.center_x = float(self.screen_rect.centerx)
            
        self.rect.centerx = int(self.center_x)
        self.rect.bottom = int(self.center_y + 30)

    def trigger_shield(self, duration=1000):
        """Activates a temporary defensive shield after getting hit."""
        self.shield_active = True
        self.shield_timer = pygame.time.get_ticks() + duration

    def update_shield(self):
        """Disable shield if duration expired."""
        if self.shield_active and pygame.time.get_ticks() > self.shield_timer:
            self.shield_active = False

    def blitme(self):
        """Draw the ship and its active glowing shield bubble."""
        self.screen.blit(self.image, self.rect)
        
        # Draw shield bubble if active
        if self.shield_active:
            self.update_shield()
            # Pulsing blue circular ring around ship
            flicker = random.randint(180, 255)
            shield_surf = pygame.Surface((90, 90), pygame.SRCALPHA)
            pygame.draw.circle(shield_surf, (0, 150, 255, flicker // 2), (45, 45), 40, 3)
            self.screen.blit(shield_surf, (self.rect.centerx - 45, self.rect.centery - 45))

import random




