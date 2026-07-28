import pygame
from pygame.sprite import Sprite
import random
import math

class Alien(Sprite):
    """A class to represent a single alien in the fleet, supporting multiple types and smart AI."""

    def __init__(self, ai_settings, screen, alien_type='normal'):
        """Initialize the alien and set its starting position based on type."""
        super().__init__()
        self.screen = screen
        self.ai_settings = ai_settings
        self.alien_type = alien_type
        
        # Load values from settings based on type
        type_settings = ai_settings.alien_types.get(self.alien_type, ai_settings.alien_types['normal'])
        self.base_speed = type_settings['speed']
        self.points = type_settings['points']
        self.color = type_settings['color']
        self.health = type_settings['health']

        # Load the alien image and set its rect attribute
        try:
            self.image = pygame.image.load('images/alien.png').convert_alpha()
            self.image = pygame.transform.scale(self.image, (60, 40))
            # Tint the alien image to represent its type
            self.image = self.tint_surface(self.image, self.color)
        except Exception as e:
            # Fallback to drawing a vector shape if image fails
            self.image = pygame.Surface((60, 40), pygame.SRCALPHA)
            pygame.draw.ellipse(self.image, self.color, (0, 0, 60, 40))
            pygame.draw.circle(self.image, (255, 255, 255), (20, 15), 5)
            pygame.draw.circle(self.image, (255, 255, 255), (40, 15), 5)
            pygame.draw.circle(self.image, (0, 0, 0), (20, 15), 2)
            pygame.draw.circle(self.image, (0, 0, 0), (40, 15), 2)
            
        self.rect = self.image.get_rect()

        # Start each new alien near the top-left of the screen
        self.rect.x = self.rect.width
        self.rect.y = self.rect.height

        # Store the alien's exact position
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        
        # Smart AI parameters
        self.state = 'patrol'  # patrol, chase, dodge, retreat, attack
        self.patrol_y = float(self.rect.y)  # Base patrol height
        self.sine_time = random.uniform(0, 100)  # For flying alien wavy movement
        self.last_shot_time = 0

    def tint_surface(self, surface, color):
        """Blend a color with the source image to tint it."""
        tinted = surface.copy()
        # Create a color surface
        color_surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        color_surf.fill((color[0], color[1], color[2], 255))
        # Blend using multiply
        tinted.blit(color_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        return tinted

    def blitme(self):
        """Draw the alien at its current location."""
        self.screen.blit(self.image, self.rect)

    def check_edges(self):
        """Return true if alien is at edge of screen"""
        screen_rect = self.screen.get_rect()
        if self.rect.right >= screen_rect.right:
            return True 
        elif self.rect.left <= 0:
            return True
        return False
            
    def update_ai(self, ships, bullets, stats):
        """Update states based on ships (players) and player bullets."""
        if not ships:
            self.state = 'patrol'
            return

        # Find closest ship
        closest_ship = None
        min_dist = 999999
        for ship in ships:
            dist = math.hypot(self.rect.centerx - ship.rect.centerx, self.rect.centery - ship.rect.centery)
            if dist < min_dist:
                min_dist = dist
                closest_ship = ship

        # 1. DODGE logic: Check if a bullet is heading directly towards the alien
        incoming_bullet = None
        for bullet in bullets:
            # Bullet is moving up (negative y speed), below the alien but close, and horizontally aligned
            if (bullet.rect.bottom > self.rect.bottom and 
                bullet.rect.top < self.rect.bottom + 180 and 
                abs(bullet.rect.centerx - self.rect.centerx) < 40):
                incoming_bullet = bullet
                break
        
        if incoming_bullet:
            self.state = 'dodge'
            # Decide to move left or right depending on where bullet is
            self.dodge_dir = 1 if incoming_bullet.rect.centerx < self.rect.centerx else -1
        # 2. RETREAT logic: Low health (though normal ones have 1, so this is mostly relevant if health > 1)
        elif self.health > 1 and self.health <= 2:
            self.state = 'retreat'
        # 3. CHASE / ATTACK: If player is relatively close
        elif min_dist < 250:
            self.state = 'attack' if random.random() < 0.4 else 'chase'
        else:
            self.state = 'patrol'

        # Execute behavior based on state
        speed_mult = stats.difficulty_factor * self.ai_settings.alien_speed_factor
        current_speed = self.base_speed * speed_mult

        if self.state == 'patrol':
            # Move in standard grid direction
            self.x += (current_speed * self.ai_settings.fleet_direction)
            if self.alien_type == 'flying':
                # Sine wave vertical bobbing
                self.sine_time += 0.05
                self.y = self.patrol_y + math.sin(self.sine_time) * 15
            else:
                self.y = self.patrol_y
            
        elif self.state == 'dodge':
            # Dash away from incoming bullet path
            self.x += current_speed * 1.5 * self.dodge_dir
            # Make sure we don't go offscreen
            screen_rect = self.screen.get_rect()
            if self.rect.left <= 0:
                self.x = 0
            elif self.rect.right >= screen_rect.right:
                self.x = screen_rect.right - self.rect.width

        elif self.state == 'chase':
            # Steer horizontally toward closest ship
            if closest_ship:
                dx = closest_ship.rect.centerx - self.rect.centerx
                move_dir = 1 if dx > 0 else -1
                self.x += current_speed * 1.2 * move_dir
                # Also drift down slightly
                self.y += current_speed * 0.2

        elif self.state == 'attack':
            # Dive downward towards the player
            if closest_ship:
                dx = closest_ship.rect.centerx - self.rect.centerx
                move_dir = 1 if dx > 0 else -1
                self.x += current_speed * 0.8 * move_dir
                self.y += current_speed * 1.5  # Heavy downward push

        elif self.state == 'retreat':
            # Flee upwards back to top of screen
            self.y = max(50.0, self.y - current_speed * 1.2)

        # Update rect positions
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def shoot(self, alien_bullets, current_time, stats):
        """Randomly fire a bullet downward based on difficulty and state."""
        # Check if alien is in a position to fire
        difficulty_mod = stats.difficulty_factor
        shoot_chance = 0.0008 * difficulty_mod
        
        # Increase shoot chance if in 'attack' or 'chase' state
        if self.state == 'attack':
            shoot_chance = 0.01 * difficulty_mod
            
        if random.random() < shoot_chance:
            # Bullet originates from bottom center of alien
            bullet = AlienBullet(self.ai_settings, self.screen, self)
            alien_bullets.add(bullet)


class AlienBullet(Sprite):
    """A bullet fired by an alien moving downwards."""
    def __init__(self, ai_settings, screen, alien):
        super().__init__()
        self.screen = screen
        self.ai_settings = ai_settings
        
        # Create bullet rect
        self.rect = pygame.Rect(0, 0, 4, 12)
        self.rect.centerx = alien.rect.centerx
        self.rect.top = alien.rect.bottom
        
        # Position decimal representation
        self.y = float(self.rect.y)
        self.color = ai_settings.alien_bullet_color
        self.speed_factor = ai_settings.alien_bullet_speed_factor

    def update(self):
        """Move the bullet down the screen."""
        self.y += self.speed_factor
        self.rect.y = int(self.y)

    def draw_bullet(self):
        """Draw the bullet on screen."""
        pygame.draw.rect(self.screen, self.color, self.rect)


    
               