import pygame
from pygame.sprite import Sprite
import random
import math
from alien import AlienBullet

class BossDrone(Sprite):
    """Mini-drone spawned by the boss that darts towards the player."""
    def __init__(self, ai_settings, screen, boss):
        super().__init__()
        self.screen = screen
        self.ai_settings = ai_settings
        
        # Draw drone programmatically
        self.image = pygame.Surface((30, 20), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, (255, 50, 50), [(0, 0), (30, 0), (15, 20)])
        pygame.draw.circle(self.image, (0, 255, 255), (15, 8), 4) # Glowing eye
        
        self.rect = self.image.get_rect()
        self.rect.centerx = boss.rect.centerx + random.randint(-40, 40)
        self.rect.bottom = boss.rect.bottom
        
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        
        # Drone speed
        self.speed_x = random.uniform(-1.5, 1.5)
        self.speed_y = random.uniform(2.5, 4.0)

    def update(self):
        """Move the drone downwards and slightly steer towards player."""
        self.x += self.speed_x
        self.y += self.speed_y
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

class Boss(Sprite):
    """A massive Boss ship with 4 behavioral phases and a health bar."""
    def __init__(self, ai_settings, screen):
        super().__init__()
        self.screen = screen
        self.ai_settings = ai_settings
        
        # Health scales with level
        self.max_health = 15
        self.health = self.max_health
        
        # Dimensions
        self.width = 180
        self.height = 80
        
        # Programmatic vector design for a boss spaceship (looks sleek & futuristic!)
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self._redraw_boss()
        
        self.rect = self.image.get_rect()
        self.screen_rect = screen.get_rect()
        
        # Center boss at top
        self.rect.centerx = self.screen_rect.centerx
        self.rect.y = 50
        
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        
        # Movement speeds
        self.speed = 1.8
        self.direction = 1 # 1 = right, -1 = left
        
        # Phase control
        self.phase = 1
        self.last_shot_time = pygame.time.get_ticks()
        self.last_drone_time = pygame.time.get_ticks()
        
        # Laser properties (Phase 2: Ranged & Dodge)
        self.laser_charging = False
        self.laser_firing = False
        self.laser_timer = 0
        self.laser_rect = pygame.Rect(0, 0, 0, 0)
        
        # Dodge state (Phase 2: evasive maneuvers)
        self.dodge_direction = 1
        self.last_dodge_time = pygame.time.get_ticks()
        
    def _redraw_boss(self):
        """Redraw the boss shape programmatically (adds metallic look and neon glows)."""
        self.image.fill((0, 0, 0, 0)) # clear
        # Main shell
        pygame.draw.ellipse(self.image, (80, 85, 100), (10, 15, 160, 50))
        # Top canopy
        pygame.draw.ellipse(self.image, (0, 150, 255), (60, 5, 60, 30))
        # Glowing panel dots
        pygame.draw.circle(self.image, (255, 50, 50) if self.phase == 4 else (0, 255, 0), (40, 45), 6)
        pygame.draw.circle(self.image, (255, 50, 50) if self.phase == 4 else (0, 255, 0), (140, 45), 6)
        pygame.draw.circle(self.image, (255, 200, 0), (90, 50), 8) # Laser node
        # Wings / side spikes
        pygame.draw.polygon(self.image, (50, 50, 60), [(10, 40), (0, 60), (30, 55)])
        pygame.draw.polygon(self.image, (50, 50, 60), [(170, 40), (180, 60), (150, 55)])

    def take_damage(self, amount=1):
        """Reduces health and updates the phases accordingly."""
        self.health -= amount
        
        # Phase transitions based on health percentage
        health_pct = self.health / self.max_health
        if health_pct > 0.75:
            self.phase = 1
        elif health_pct > 0.50:
            self.phase = 2
        elif health_pct > 0.25:
            self.phase = 3
        else:
            self.phase = 4
            
        self._redraw_boss()
        return self.health <= 0

    def update_behavior(self, ships, bullets, alien_bullets, drones, sound_manager):
        """Main boss AI logic."""
        if not ships:
            return

        # Simple ping-pong movement horizontally at the top
        self.x += self.speed * self.direction * (1.3 if self.phase == 4 else 1.0)
        self.rect.x = int(self.x)
        
        if self.rect.right >= self.screen_rect.right:
            self.direction = -1
            self.x = self.screen_rect.right - self.width
        elif self.rect.left <= 0:
            self.direction = 1
            self.x = 0

        # Run phase-specific behaviors
        current_time = pygame.time.get_ticks()
        
        if self.phase == 1:
            # Phase 1: Melee Aggression — Fast burst fire, close-range pressure
            if current_time - self.last_shot_time > 800:
                self.last_shot_time = current_time
                sound_manager.play('laser')
                # Double bullet release from both wing cannons
                bullet1 = AlienBullet(self.ai_settings, self.screen, self)
                bullet1.rect.x = self.rect.left + 40
                bullet2 = AlienBullet(self.ai_settings, self.screen, self)
                bullet2.rect.x = self.rect.right - 40
                alien_bullets.add(bullet1, bullet2)
                
        elif self.phase == 2:
            # Phase 2: Ranged & Dodge — Laser beam + evasive maneuvers
            # Evasive dodge: boss shifts direction every 1.2s to avoid player bullets
            if current_time - self.last_dodge_time > 1200:
                self.last_dodge_time = current_time
                self.dodge_direction *= -1  # Reverse dodge direction
            # Apply extra evasive horizontal offset while NOT firing laser
            if not self.laser_charging and not self.laser_firing:
                dodge_offset = self.dodge_direction * 2.0
                self.x = max(0, min(self.screen_rect.right - self.width, self.x + dodge_offset))
                
            # Laser Attack: Charges a wide vertical beam, then fires
            if not self.laser_charging and not self.laser_firing:
                # Start charge phase
                self.laser_charging = True
                self.laser_timer = current_time
                self.laser_rect = pygame.Rect(self.rect.centerx - 15, self.rect.bottom, 30, self.screen_rect.height - self.rect.bottom)
            
            elapsed = current_time - self.laser_timer
            if self.laser_charging:
                # Guide beam rendering: flickering red target warning line
                if elapsed > 1500:  # 1.5s charge complete
                    self.laser_charging = False
                    self.laser_firing = True
                    self.laser_timer = current_time
                    sound_manager.play('boss_laser')
            elif self.laser_firing:
                # Expanding laser beam (damages player on collision)
                self.laser_rect.x = self.rect.centerx - 40
                self.laser_rect.width = 80
                
                # Check hits against ships
                for ship in ships:
                    if self.laser_rect.colliderect(ship.rect):
                        # Ship gets hit — main loop handles ship_hit logic
                        pass
                
                if elapsed > 1200:  # 1.2s firing complete
                    self.laser_firing = False
                
        elif self.phase == 3:
            # Phase 3: Summon Minions — Calls drone allies for area control
            if current_time - self.last_drone_time > 2000:
                self.last_drone_time = current_time
                sound_manager.play('menu_select')
                for _ in range(2):
                    drone = BossDrone(self.ai_settings, self.screen, self)
                    drones.add(drone)
            # Also keeps up suppressing fire while drones are active (slower rate)
            if current_time - self.last_shot_time > 1500:
                self.last_shot_time = current_time
                bullet = AlienBullet(self.ai_settings, self.screen, self)
                alien_bullets.add(bullet)

        elif self.phase == 4:
            # Phase 4: Enrage Mode — Unpredictable predictive targeting, deadly combo AI
            # Predicts player movement and pre-fires bullets to their future position
            closest_ship = ships[0]  # Focus on player 1
            if current_time - self.last_shot_time > 600:
                self.last_shot_time = current_time
                sound_manager.play('laser')
                
                # Compute estimated future position based on player's current movement direction
                offset = 0
                if closest_ship.moving_right:
                    offset = 120
                elif closest_ship.moving_left:
                    offset = -120
                    
                predicted_x = closest_ship.rect.centerx + offset
                # Aim bullet towards predicted position
                bullet = AlienBullet(self.ai_settings, self.screen, self)
                bullet.rect.centerx = self.rect.centerx
                bullet.y = float(self.rect.bottom)
                dx = predicted_x - self.rect.centerx
                dy = self.screen_rect.height - self.rect.bottom
                time_steps = dy / bullet.speed_factor
                bullet.speed_x = dx / time_steps if time_steps > 0 else 0
                
                # Dynamically override bullet update for diagonal trajectory
                def predicted_update(b_self):
                    b_self.y += b_self.speed_factor
                    b_self.rect.y = int(b_self.y)
                    b_self.rect.x = int(b_self.rect.x + b_self.speed_x)
                
                import types
                bullet.update = types.MethodType(predicted_update, bullet)
                alien_bullets.add(bullet)

    def draw_boss_ui(self):
        """Draws a beautiful neon HUD health bar and warnings."""
        # Draw Health Bar at the top center of the screen
        bar_width = 400
        bar_height = 16
        bar_x = (self.screen_rect.width - bar_width) // 2
        bar_y = 20
        
        # Border
        pygame.draw.rect(self.screen, (100, 100, 110), (bar_x - 2, bar_y - 2, bar_width + 4, bar_height + 4), 2)
        # Background
        pygame.draw.rect(self.screen, (40, 20, 20), (bar_x, bar_y, bar_width, bar_height))
        # Health filling (glowing neon red/orange)
        health_width = int(bar_width * (self.health / self.max_health))
        if health_width > 0:
            color = (255, 50, 50) if self.phase == 4 else (255, 120, 0)
            pygame.draw.rect(self.screen, color, (bar_x, bar_y, health_width, bar_height))
            
        # Draw Phase label
        font = pygame.font.SysFont(None, 24)
        lang_text = self.ai_settings.texts[self.ai_settings.language]["boss_health"]
        label = font.render(f"{lang_text} (PHASE {self.phase})", True, (255, 255, 255))
        self.screen.blit(label, (bar_x, bar_y - 18))

        # Draw charging laser guides
        if self.laser_charging:
            # Draw thin target line
            flicker = random.randint(0, 1)
            if flicker:
                pygame.draw.line(self.screen, (255, 0, 0), (self.rect.centerx, self.rect.bottom), (self.rect.centerx, self.screen_rect.height), 2)
                
        elif self.laser_firing:
            # Draw full thick neon red column with white core
            laser_left = self.rect.centerx - 40
            laser_width = 80
            # Outer red glow
            s = pygame.Surface((laser_width, self.screen_rect.height), pygame.SRCALPHA)
            s.fill((255, 0, 0, 120))
            self.screen.blit(s, (laser_left, self.rect.bottom))
            # Inner white core
            pygame.draw.rect(self.screen, (255, 255, 255), (self.rect.centerx - 15, self.rect.bottom, 30, self.screen_rect.height))
