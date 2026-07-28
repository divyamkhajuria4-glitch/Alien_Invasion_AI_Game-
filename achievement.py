import pygame

class Achievement:
    def __init__(self, key, title, desc, icon="🏆"):
        self.key = key
        self.title = title
        self.desc = desc
        self.icon = icon

class AchievementEngine:
    """Manages unlocking achievements and rendering notifications."""
    def __init__(self, ai_settings, stats, sound_manager):
        self.settings = ai_settings
        self.stats = stats
        self.sound_manager = sound_manager
        
        # Define achievements
        self.badge_definitions = [
            Achievement("first_kill", "First Blood", "Eliminate your first alien enemy.", "👽"),
            Achievement("alien_hunter", "Alien Hunter", "Eradicate 100 alien ships.", "👾"),
            Achievement("survivor", "Survivor", "Survive for 3 minutes in a single run.", "⏱️"),
            Achievement("elite_defender", "Elite Defender", "Reach Wave Level 5.", "🎖️"),
            Achievement("boss_buster", "Boss Buster", "Defeat the Alien Flagship boss.", "🛸"),
            Achievement("sharp_shooter", "Sharp Shooter", "Complete a level with >80% accuracy.", "🎯")
        ]
        
        # Display Banner state
        self.banner_active = False
        self.banner_title = ""
        self.banner_desc = ""
        self.banner_y = -80.0
        self.banner_timer = 0
        self.slide_speed = 4.0
        
    def check_achievements(self, save_manager):
        """Check all stats for new unlocks, trigger banners, and write saves."""
        new_unlock = False
        
        for ach in self.badge_definitions:
            if ach.key in self.stats.achievements_unlocked:
                continue
                
            unlocked = False
            
            if ach.key == "first_kill" and self.stats.kills >= 1:
                unlocked = True
            elif ach.key == "alien_hunter" and self.stats.kills >= 100:
                unlocked = True
            elif ach.key == "survivor" and self.stats.get_survival_time() >= 180:
                unlocked = True
            elif ach.key == "elite_defender" and self.stats.level >= 5:
                unlocked = True
            elif ach.key == "sharp_shooter" and self.stats.get_accuracy() >= 0.80 and self.stats.bullets_fired >= 20:
                unlocked = True
                
            if unlocked:
                self.stats.achievements_unlocked.append(ach.key)
                self.trigger_banner(ach)
                new_unlock = True
                
        if new_unlock:
            # Auto-save changes
            save_manager.save_profile(
                self.settings.current_profile,
                self.stats.level,
                self.stats.score,
                self.stats.ships_left,
                self.stats.achievements_unlocked
            )

    def trigger_banner(self, ach):
        """Activates sliding unlock popup."""
        self.banner_active = True
        self.banner_title = ach.title
        self.banner_desc = ach.desc
        self.banner_icon = ach.icon
        self.banner_y = -100.0
        self.banner_timer = pygame.time.get_ticks()
        self.sound_manager.play('achievement')

    def update(self):
        """Updates slide position of popup."""
        if not self.banner_active:
            return
            
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.banner_timer
        
        if elapsed < 800:
            # Slide Down
            self.banner_y = min(20.0, self.banner_y + self.slide_speed)
        elif elapsed < 3200:
            # Sit in place
            self.banner_y = 20.0
        elif elapsed < 4000:
            # Slide Up
            self.banner_y -= self.slide_speed
        else:
            self.banner_active = False

    def draw_banner(self, screen):
        """Draws a glassy glowing achievement card."""
        if not self.banner_active:
            return
            
        width, height = 360, 70
        rect_x = (screen.get_rect().width - width) // 2
        rect_y = int(self.banner_y)
        
        # semi-transparent panel background with neon border
        s = pygame.Surface((width, height), pygame.SRCALPHA)
        s.fill((15, 30, 45, 235))  # Dark blue-grey translucent
        pygame.draw.rect(s, (0, 255, 150), (0, 0, width, height), 2)  # Glowing emerald border
        
        # Text rendering
        font_title = pygame.font.SysFont(None, 24, bold=True)
        font_desc = pygame.font.SysFont(None, 18)
        font_icon = pygame.font.SysFont("segoeuiemoji", 36, bold=True)  # Try emoji
        
        # Render icon
        icon_surface = font_icon.render(self.banner_icon, True, (255, 255, 255))
        s.blit(icon_surface, (15, 10))
        
        # Render texts
        title_surf = font_title.render(f"UNLOCKED: {self.banner_title}", True, (0, 255, 150))
        desc_surf = font_desc.render(self.banner_desc, True, (200, 210, 220))
        
        s.blit(title_surf, (65, 15))
        s.blit(desc_surf, (65, 40))
        
        screen.blit(s, (rect_x, rect_y))
