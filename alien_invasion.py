import pygame
from pygame.sprite import Group
from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from particle_system import ParticleSystem
from sound_manager import SoundManager
from save_manager import SaveManager
from achievement import AchievementEngine
from cv_controller import CVController
from multiplayer import LANMultiplayer
import game_functions as gf

def run_game():
    # Initialize game window and settings
    pygame.init()
    ai_settings = Settings()
    
    screen = pygame.display.set_mode((ai_settings.screen_width, ai_settings.screen_height))
    pygame.display.set_caption("Alien Invasion AI - Upgraded")
    
    # Track FPS
    clock = pygame.time.Clock()
    
    # Initialize Save profile & audio synth manager
    save_manager = SaveManager()
    ai_settings.save_manager = save_manager  # Pass save_manager reference inside settings
    sound_manager = SoundManager(ai_settings)
    
    # Initialize background/foreground space particles
    particles = ParticleSystem(ai_settings)
    
    # Create the menu buttons
    screen_rect = screen.get_rect()
    
    play_button = Button(ai_settings, screen, "Play Game")
    play_button.rect.centery = screen_rect.centery - 60
    play_button.prep_msg("Play Game")
    
    settings_button = Button(ai_settings, screen, "Settings")
    settings_button.rect.centery = screen_rect.centery + 20
    settings_button.prep_msg("Settings")
    
    # Settings menu sub-buttons
    coop_button = Button(ai_settings, screen, "Co-op Mode: OFF")
    coop_button.rect.centery = screen_rect.centery - 100
    coop_button.prep_msg("Co-op Mode: OFF")
    
    gesture_button = Button(ai_settings, screen, "Gesture Control: OFF")
    gesture_button.rect.centery = screen_rect.centery - 30
    gesture_button.prep_msg("Gesture Control: OFF")
    
    lang_button = Button(ai_settings, screen, "Language: EN")
    lang_button.rect.centery = screen_rect.centery + 40
    lang_button.prep_msg("Language: EN")
    
    back_button = Button(ai_settings, screen, "Back")
    back_button.rect.centery = screen_rect.centery + 110
    back_button.prep_msg("Back")
    
    # Game stats & scoreboard
    stats = GameStats(ai_settings)
    sb = Scoreboard(ai_settings, screen, stats)
    stats.menu_state = "main"  # Set initial start screen
    
    # Load profile data if available
    profile_data = save_manager.load_profile(ai_settings.current_profile)
    stats.high_score = profile_data.get("high_score", 0)
    stats.achievements_unlocked = profile_data.get("achievements", [])
    sb.prep_high_score()
    
    # Initialize achievements engine
    achievement_engine = AchievementEngine(ai_settings, stats, sound_manager)
    
    # Initialize CV hand gesture controller
    cv_controller = CVController(ai_settings)
    
    # Initialize LAN Multiplayer sync
    lan_sync = LANMultiplayer(ai_settings, stats)
    
    # Create player ships
    ship1 = Ship(ai_settings, screen, player_num=1)
    ship2 = Ship(ai_settings, screen, player_num=2)  # Secondary player ship (WASD)
    
    # Bullet & enemy groups
    bullets = Group()
    alien_bullets = Group()
    aliens = Group()
    boss_group = Group()
    drones = Group()
    
    # CV Shooting Throttle
    last_cv_shot = 0
    
    # Start loop
    while True:
        # 1. Event queue checks
        gf.check_events(ai_settings, screen, stats, sb, play_button, settings_button,
                        back_button, coop_button, gesture_button, lang_button,
                        save_manager, achievement_engine, sound_manager, cv_controller,
                        ship1, ship2, aliens, boss_group, bullets, alien_bullets, drones)
        
        # 2. Update logic when playing
        if stats.game_active and not stats.game_paused:
            # Gesture Control overrides
            if ai_settings.gesture_control and cv_controller.running:
                # Mirror controls to Ship 1
                if cv_controller.move_left:
                    ship1.moving_left = True
                    ship1.moving_right = False
                elif cv_controller.move_right:
                    ship1.moving_right = True
                    ship1.moving_left = False
                else:
                    ship1.moving_left = False
                    ship1.moving_right = False
                    
                # CV fire check (throttled at 350ms intervals)
                current_time = pygame.time.get_ticks()
                if cv_controller.fire and current_time - last_cv_shot > 350:
                    last_cv_shot = current_time
                    gf.fire_bullet(ai_settings, screen, ship1, bullets, sound_manager, stats)
            
            # Update players
            ship1.update()
            if ai_settings.local_coop:
                ship2.update()
                
            # Update bullets, collisions & alien actions
            gf.update_bullets(ai_settings, screen, stats, sb, sound_manager, save_manager,
                              achievement_engine, particles, ship1, ship2, aliens, boss_group,
                              bullets, alien_bullets, drones)
                              
            gf.update_aliens(ai_settings, stats, sb, screen, sound_manager, particles,
                             ship1, ship2, aliens, boss_group, bullets, alien_bullets, drones)
                             
            # Check for new achievement unlocks
            achievement_engine.check_achievements(save_manager)
            
        # 3. Update particle visual clocks (runs in menus too!)
        particles.update()
        achievement_engine.update()
        
        # 4. Render frames
        gf.update_screen(ai_settings, screen, stats, sb, particles, play_button, settings_button,
                         back_button, coop_button, gesture_button, lang_button, cv_controller,
                         ship1, ship2, aliens, boss_group, bullets, alien_bullets, drones)
                         
        # Blit achievement banner notifications
        if achievement_engine.banner_active:
            achievement_engine.draw_banner(screen)
            pygame.display.flip()
            
        clock.tick(60)

run_game()


