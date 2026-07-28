import sys
import time
import random
import pygame
from pygame.sprite import Group

from bullet import Bullet
from alien import Alien, AlienBullet
from boss import Boss, BossDrone
from particle_system import ParticleSystem

# --------------------------------------------------
# EVENT HANDLING
# --------------------------------------------------
def check_events(ai_settings, screen, stats, sb, play_button, settings_button,
                 back_button, coop_button, gesture_button, lang_button,
                 save_manager, achievement_engine, sound_manager, cv_controller,
                 ship1, ship2, aliens, boss_group, bullets, alien_bullets, drones):
    """Respond to keypresses and mouse events."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            cleanup_and_exit(cv_controller, sound_manager)

        elif event.type == pygame.KEYDOWN:
            check_keydown_events(event, ai_settings, screen, stats, sb, sound_manager,
                                 save_manager, cv_controller, ship1, ship2, aliens,
                                 boss_group, bullets, alien_bullets, drones)

        elif event.type == pygame.KEYUP:
            check_keyup_events(event, ship1, ship2)

        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            check_mouse_clicks(ai_settings, screen, stats, sb, play_button, settings_button,
                               back_button, coop_button, gesture_button, lang_button,
                               save_manager, sound_manager, cv_controller, ship1, ship2,
                               aliens, boss_group, bullets, alien_bullets, drones, mouse_x, mouse_y)


def cleanup_and_exit(cv_controller, sound_manager):
    """Gracefully close background camera threads, stop music, and close pygame."""
    cv_controller.stop()
    sound_manager.stop_music()
    pygame.quit()
    sys.exit()


def check_keydown_events(event, ai_settings, screen, stats, sb, sound_manager,
                         save_manager, cv_controller, ship1, ship2, aliens,
                         boss_group, bullets, alien_bullets, drones):
    """Respond to key presses."""
    # Active Game Keys
    if stats.game_active and not stats.game_paused:
        # Player 1 controls (Arrows)
        if event.key == pygame.K_RIGHT:
            ship1.moving_right = True
        elif event.key == pygame.K_LEFT:
            ship1.moving_left = True
        elif event.key == pygame.K_UP:
            ship1.moving_up = True
        elif event.key == pygame.K_DOWN:
            ship1.moving_down = True
        elif event.key == pygame.K_SPACE:
            fire_bullet(ai_settings, screen, ship1, bullets, sound_manager, stats)

        # Player 2 controls (WASD) - Only active if Co-op is enabled
        if ai_settings.local_coop:
            if event.key == pygame.K_d:
                ship2.moving_right = True
            elif event.key == pygame.K_a:
                ship2.moving_left = True
            elif event.key == pygame.K_w:
                ship2.moving_up = True
            elif event.key == pygame.K_s:
                ship2.moving_down = True
            elif event.key == pygame.K_LSHIFT:
                fire_bullet(ai_settings, screen, ship2, bullets, sound_manager, stats)

        # Pause / Menu key
        if event.key in [pygame.K_ESCAPE, pygame.K_p]:
            stats.game_paused = True
            sound_manager.play('menu_select')
            pygame.mouse.set_visible(True)

    # Inactive / Paused / Game Over state keys
    else:
        if event.key == pygame.K_q:
            cleanup_and_exit(cv_controller, sound_manager)
        elif event.key == pygame.K_r and not stats.game_active:
            # Restart game directly from game over screen
            start_new_game(ai_settings, screen, stats, sb, sound_manager, cv_controller,
                           ship1, ship2, aliens, boss_group, bullets, alien_bullets, drones)
        elif event.key in [pygame.K_ESCAPE, pygame.K_p] and stats.game_paused:
            # Resume on ESC inside pause menu
            stats.game_paused = False
            pygame.mouse.set_visible(False)
            sound_manager.play('menu_select')


def check_keyup_events(event, ship1, ship2):
    """Respond to key releases."""
    # Player 1
    if event.key == pygame.K_RIGHT:
        ship1.moving_right = False
    elif event.key == pygame.K_LEFT:
        ship1.moving_left = False
    elif event.key == pygame.K_UP:
        ship1.moving_up = False
    elif event.key == pygame.K_DOWN:
        ship1.moving_down = False

    # Player 2
    if event.key == pygame.K_d:
        ship2.moving_right = False
    elif event.key == pygame.K_a:
        ship2.moving_left = False
    elif event.key == pygame.K_w:
        ship2.moving_up = False
    elif event.key == pygame.K_s:
        ship2.moving_down = False


def check_mouse_clicks(ai_settings, screen, stats, sb, play_button, settings_button,
                       back_button, coop_button, gesture_button, lang_button,
                       save_manager, sound_manager, cv_controller, ship1, ship2,
                       aliens, boss_group, bullets, alien_bullets, drones, mouse_x, mouse_y):
    """Handles mouse click logic across multiple game menus."""
    # 1. Main menu clicks
    if not stats.game_active and not stats.game_paused and stats.total_time_alive == 0:
        if play_button.rect.collidepoint(mouse_x, mouse_y):
            sound_manager.play('menu_select')
            start_new_game(ai_settings, screen, stats, sb, sound_manager, cv_controller,
                           ship1, ship2, aliens, boss_group, bullets, alien_bullets, drones)
        elif settings_button.rect.collidepoint(mouse_x, mouse_y):
            sound_manager.play('menu_select')
            stats.menu_state = "settings"

    # 2. Settings menu clicks
    elif stats.menu_state == "settings":
        if back_button.rect.collidepoint(mouse_x, mouse_y):
            sound_manager.play('menu_select')
            stats.menu_state = "main"
        elif coop_button.rect.collidepoint(mouse_x, mouse_y):
            sound_manager.play('menu_select')
            ai_settings.local_coop = not ai_settings.local_coop
            # Re-position ship centers
            ship1.center_ship()
            ship2.center_ship()
            coop_txt = ai_settings.texts[ai_settings.language]["coop"]
            coop_button.prep_msg(f"{coop_txt}: {'ON' if ai_settings.local_coop else 'OFF'}")
        elif gesture_button.rect.collidepoint(mouse_x, mouse_y):
            sound_manager.play('menu_select')
            ai_settings.gesture_control = not ai_settings.gesture_control
            if ai_settings.gesture_control:
                started = cv_controller.start()
                if not started:
                    ai_settings.gesture_control = False
            else:
                cv_controller.stop()
            gest_txt = ai_settings.texts[ai_settings.language]["gesture"]
            gesture_button.prep_msg(f"{gest_txt}: {'ON' if ai_settings.gesture_control else 'OFF'}")
        elif lang_button.rect.collidepoint(mouse_x, mouse_y):
            sound_manager.play('menu_select')
            # Toggle language en -> es -> fr
            langs = ["en", "es", "fr"]
            idx = (langs.index(ai_settings.language) + 1) % len(langs)
            ai_settings.language = langs[idx]
            
            # Re-prep labels
            lang_lbl = ai_settings.texts[ai_settings.language]["lang_label"]
            lang_button.prep_msg(f"{lang_lbl}: {ai_settings.language.upper()}")
            
            # Refresh other menu labels
            lang_texts = ai_settings.texts[ai_settings.language]
            play_button.prep_msg(lang_texts["play"])
            settings_button.prep_msg(lang_texts["settings"])
            back_button.prep_msg(lang_texts["back"])
            
            coop_txt = lang_texts["coop"]
            coop_button.prep_msg(f"{coop_txt}: {'ON' if ai_settings.local_coop else 'OFF'}")
            
            gest_txt = lang_texts["gesture"]
            gesture_button.prep_msg(f"{gest_txt}: {'ON' if ai_settings.gesture_control else 'OFF'}")

    # 3. Pause menu clicks
    elif stats.game_paused:
        # Check if click on Resume panel or Resume button
        # Resume if clicked anywhere, or we can add a specific button. Let's resume if Play button is clicked
        if play_button.rect.collidepoint(mouse_x, mouse_y):
            sound_manager.play('menu_select')
            stats.game_paused = False
            pygame.mouse.set_visible(False)


def start_new_game(ai_settings, screen, stats, sb, sound_manager, cv_controller,
                   ship1, ship2, aliens, boss_group, bullets, alien_bullets, drones):
    """Resets states and initiates clean wave generation."""
    ai_settings.initialize_dynamic_settings()
    stats.reset_stats()
    stats.game_active = True
    stats.game_paused = False
    stats.menu_state = "playing"

    # Reset HUD graphics
    sb.prep_score()
    sb.prep_high_score()
    sb.prep_level()
    sb.prep_ships()

    # Empty sprites
    aliens.empty()
    boss_group.empty()
    bullets.empty()
    alien_bullets.empty()
    drones.empty()

    # Re-center ships and trigger intro shields
    ship1.center_ship()
    ship1.trigger_shield(1500)
    if ai_settings.local_coop:
        ship2.center_ship()
        ship2.trigger_shield(1500)

    # Spawn fleet & start music loop
    create_fleet(ai_settings, screen, ship1, aliens, boss_group, stats)
    sound_manager.start_music()
    sound_manager.set_music_intensity(False)

    # Hide cursor
    pygame.mouse.set_visible(False)


# --------------------------------------------------
# SHOOTING & BULLET MANAGEMENT
# --------------------------------------------------
def fire_bullet(ai_settings, screen, ship, bullets, sound_manager, stats):
    """Fires a player bullet if limits permit."""
    if len(bullets) < ai_settings.bullets_allowed:
        bullets.add(Bullet(ai_settings, screen, ship))
        stats.bullets_fired += 1
        sound_manager.play('laser')


def update_bullets(ai_settings, screen, stats, sb, sound_manager, save_manager,
                   achievement_engine, particles, ship1, ship2, aliens, boss_group,
                   bullets, alien_bullets, drones):
    """Updates active player and alien bullets, resolving collisions."""
    bullets.update()
    alien_bullets.update()
    drones.update()

    # Remove bullets off screen
    for bullet in bullets.copy():
        if bullet.rect.bottom <= 0:
            bullets.remove(bullet)
            
    for ab in alien_bullets.copy():
        if ab.rect.top >= ai_settings.screen_height:
            alien_bullets.remove(ab)

    # Resolve player bullet vs alien fleet collision
    check_bullet_alien_collisions(ai_settings, screen, stats, sb, sound_manager,
                                  save_manager, achievement_engine, particles,
                                  ship1, ship2, aliens, boss_group, bullets, alien_bullets, drones)

    # Resolve alien bullet and drone vs player ships collision
    check_enemy_player_collisions(ai_settings, screen, stats, sb, sound_manager,
                                  particles, ship1, ship2, alien_bullets, drones, aliens, bullets)


def check_bullet_alien_collisions(ai_settings, screen, stats, sb, sound_manager,
                                  save_manager, achievement_engine, particles,
                                  ship1, ship2, aliens, boss_group, bullets, alien_bullets, drones):
    """Checks laser impact on regular aliens or boss flagship."""
    # 1. Normal fleet collisions
    collisions = pygame.sprite.groupcollide(bullets, aliens, True, True)

    if collisions:
        for hit_aliens in collisions.values():
            for alien in hit_aliens:
                stats.score += alien.points * stats.difficulty_factor
                stats.kills += 1
                stats.bullets_hit += 1
                sound_manager.play('explosion')
                # Orange spark blast
                particles.create_explosion(alien.rect.centerx, alien.rect.centery, alien.color)
                
                # Dynamic reaction speed logging: measure time elapsed
                elapsed = time.time() - stats.start_time
                stats.reaction_times.append(elapsed / max(1, stats.kills))
            
            sb.prep_score()
            check_high_score(stats, sb)

    # 2. Boss collisions
    if boss_group:
        boss = boss_group.sprites()[0]
        boss_hits = pygame.sprite.spritecollide(boss, bullets, True)
        if boss_hits:
            for hit in boss_hits:
                stats.bullets_hit += 1
                particles.create_bullet_spark(hit.rect.centerx, hit.rect.top, (255, 200, 0))
                
                # Deal damage
                boss_killed = boss.take_damage(1)
                sound_manager.play('hit')
                
                if boss_killed:
                    stats.score += boss.points * stats.difficulty_factor
                    stats.kills += 5
                    sound_manager.play('explosion')
                    particles.create_explosion(boss.rect.centerx, boss.rect.centery, (255, 200, 0), count=50)
                    boss_group.empty()
                    drones.empty()
                    
                    # Award Boss achievement
                    if "boss_buster" not in stats.achievements_unlocked:
                        stats.achievements_unlocked.append("boss_buster")
                        achievement_engine.trigger_banner(achievement_engine.badge_definitions[4])
                    
                    sb.prep_score()
                    check_high_score(stats, sb)
                    
                    # Clear level & advance
                    advance_level(ai_settings, screen, stats, sb, sound_manager,
                                  save_manager, achievement_engine, ship1, ship2,
                                  aliens, boss_group, bullets, alien_bullets, drones)

    # 3. Wave completion check
    if len(aliens) == 0 and len(boss_group) == 0:
        advance_level(ai_settings, screen, stats, sb, sound_manager,
                      save_manager, achievement_engine, ship1, ship2,
                      aliens, boss_group, bullets, alien_bullets, drones)


def advance_level(ai_settings, screen, stats, sb, sound_manager, save_manager,
                  achievement_engine, ship1, ship2, aliens, boss_group, bullets,
                  alien_bullets, drones):
    """Handles level transition, resets positions, procedural speeds, and auto-saves."""
    bullets.empty()
    alien_bullets.empty()
    drones.empty()
    
    # Check sharp shooter achievement for previous wave
    if stats.get_accuracy() >= 0.80 and stats.bullets_fired >= 15:
        if "sharp_shooter" not in stats.achievements_unlocked:
            stats.achievements_unlocked.append("sharp_shooter")
            achievement_engine.trigger_banner(achievement_engine.badge_definitions[5])
            
    # Advance wave level
    stats.level += 1
    sb.prep_level()
    sound_manager.play('level_up')

    # Re-apply temporary shield safety
    ship1.center_ship()
    ship1.trigger_shield(1500)
    if ai_settings.local_coop:
        ship2.center_ship()
        ship2.trigger_shield(1500)

    # Procedural next wave
    create_fleet(ai_settings, screen, ship1, aliens, boss_group, stats)
    
    # Switch music mood back to normal
    sound_manager.set_music_intensity(False)

    # Trigger profile auto save
    save_manager.save_profile(
        ai_settings.current_profile,
        stats.level,
        stats.score,
        stats.ships_left,
        stats.achievements_unlocked
    )


def check_enemy_player_collisions(ai_settings, screen, stats, sb, sound_manager,
                                  particles, ship1, ship2, alien_bullets, drones, aliens, bullets):
    """Processes alien bullets, kamikaze drones, and ships colliders."""
    # Active players list
    players = [ship1]
    if ai_settings.local_coop:
        players.append(ship2)
        
    for ship in players:
        if ship.shield_active:
            continue
            
        # 1. Collision with alien bullets
        bullet_hits = pygame.sprite.spritecollide(ship, alien_bullets, True)
        # 2. Collision with drones
        drone_hits = pygame.sprite.spritecollide(ship, drones, True)
        # 3. Collision with standard fleet aliens
        alien_hits = pygame.sprite.spritecollide(ship, aliens, True)
        
        if bullet_hits or drone_hits or alien_hits:
            sound_manager.play('hit')
            particles.create_explosion(ship.rect.centerx, ship.rect.top, (0, 150, 255), count=15)
            ship_hit(ai_settings, screen, stats, sb, sound_manager, particles, ship1, ship2, aliens, None, bullets)
            break


def check_high_score(stats, sb):
    """Sync and save high scores."""
    if stats.score > stats.high_score:
        stats.high_score = stats.score
        sb.prep_high_score()


# --------------------------------------------------
# FLEET CREATION (PROCEDURAL)
# --------------------------------------------------
def create_fleet(ai_settings, screen, ship, aliens, boss_group, stats):
    """Procedurally generates the enemy waves. Level 5, 10, etc are Boss Waves."""
    # Use level number as random seed to guarantee consistent procedurally generated waves per level
    random.seed(stats.level)

    # Boss waves
    if stats.level % 5 == 0:
        boss = Boss(ai_settings, screen)
        # Scale boss health by level multiplier
        boss.max_health = 15 + stats.level * 3
        boss.health = boss.max_health
        boss_group.add(boss)
        return

    # Normal procedural grids
    alien_dummy = Alien(ai_settings, screen)
    alien_width = alien_dummy.rect.width
    alien_height = alien_dummy.rect.height

    # Calculate layouts
    available_space_x = ai_settings.screen_width - (2 * alien_width)
    number_aliens_x = available_space_x // (2 * alien_width)

    ship_height = ship.rect.height
    available_space_y = (ai_settings.screen_height - (4 * alien_height) - ship_height)
    number_rows = min(5, max(2, available_space_y // (2 * alien_height)))

    # Determine mix of aliens based on level
    # Higher levels spawn more 'fast' and 'flying' types
    for row in range(number_rows):
        for alien_number in range(number_aliens_x):
            # Select type
            roll = random.random()
            # Level 1: 100% normal
            # Level 2: 80% normal, 20% fast
            # Level 3: 60% normal, 30% fast, 10% flying
            fast_chance = min(0.4, (stats.level - 1) * 0.1)
            flying_chance = min(0.3, (stats.level - 2) * 0.1)
            
            if roll < flying_chance:
                alien_type = 'flying'
            elif roll < flying_chance + fast_chance:
                alien_type = 'fast'
            else:
                alien_type = 'normal'
                
            create_alien(ai_settings, screen, aliens, alien_number, row, alien_type)


def create_alien(ai_settings, screen, aliens, alien_number, row_number, alien_type):
    """Creates a single alien within grid patterns."""
    alien = Alien(ai_settings, screen, alien_type)
    alien_width = alien.rect.width
    alien.x = alien_width + 2 * alien_width * alien_number
    alien.y = alien.rect.height + 2 * alien.rect.height * row_number
    alien.patrol_y = alien.y
    alien.rect.x = int(alien.x)
    alien.rect.y = int(alien.y)
    aliens.add(alien)


# --------------------------------------------------
# ALIEN UPDATES & SHIP HITS
# --------------------------------------------------
def update_aliens(ai_settings, stats, sb, screen, sound_manager, particles,
                  ship1, ship2, aliens, boss_group, bullets, alien_bullets, drones):
    """Updates position states of all alien ships and checks screen limits."""
    # Active players list
    players = [ship1]
    if ai_settings.local_coop:
        players.append(ship2)

    # 1. Update Boss flagship if active
    if boss_group:
        boss = boss_group.sprites()[0]
        boss.update_behavior(players, bullets, alien_bullets, drones, sound_manager)
        
        # Check laser collision with ships
        if boss.laser_firing:
            for ship in players:
                if not ship.shield_active and boss.laser_rect.colliderect(ship.rect):
                    sound_manager.play('hit')
                    ship_hit(ai_settings, screen, stats, sb, sound_manager, particles, ship1, ship2, aliens, boss_group, bullets)
        
        # Intense music during Phase 4 or if player has 1 health
        if boss.phase == 4 or stats.ships_left <= 1:
            sound_manager.set_music_intensity(True)
        else:
            sound_manager.set_music_intensity(False)
        return

    # 2. Update regular fleet AIs
    fleet_change_dir = False
    
    for alien in aliens.sprites():
        # Update individual AI decision making
        alien.update_ai(players, bullets, stats)
        # Handle random firing
        alien.shoot(alien_bullets, pygame.time.get_ticks(), stats)
        
        # Check edges to steer grid direction
        if alien.state == 'patrol' and alien.check_edges():
            fleet_change_dir = True

        # Check collision with ships directly
        for ship in players:
            if not ship.shield_active and pygame.sprite.collide_rect(alien, ship):
                sound_manager.play('hit')
                ship_hit(ai_settings, screen, stats, sb, sound_manager, particles, ship1, ship2, aliens, boss_group, bullets)
                return

        # Check if aliens reached bottom
        if alien.rect.bottom >= ai_settings.screen_height:
            ship_hit(ai_settings, screen, stats, sb, sound_manager, particles, ship1, ship2, aliens, boss_group, bullets)
            return

    # If patrol aliens reached boundaries, shift entire grid down and flip direction
    if fleet_change_dir:
        change_fleet_direction(ai_settings, aliens)

    # Intense music if player low health
    if stats.ships_left <= 1:
        sound_manager.set_music_intensity(True)
    else:
        sound_manager.set_music_intensity(False)


def change_fleet_direction(ai_settings, aliens):
    """Drops the fleet rows and flips direction."""
    for alien in aliens.sprites():
        if alien.state == 'patrol':
            alien.patrol_y += ai_settings.fleet_drop_speed
            # Shift individual y straight away if in patrol
            alien.y = alien.patrol_y
            alien.rect.y = int(alien.y)
    ai_settings.fleet_direction *= -1


def ship_hit(ai_settings, screen, stats, sb, sound_manager, particles,
             ship1, ship2, aliens, boss_group, bullets):
    """Responds to player losing a life, updates stats and HUD."""
    if stats.ships_left > 1:
        stats.ships_left -= 1
        sb.prep_ships()
        
        # Trigger shield invulnerability for all ships
        ship1.trigger_shield(1500)
        if ai_settings.local_coop:
            ship2.trigger_shield(1500)
            
        # Draw dynamic explosion particles at hit point
        particles.create_explosion(ship1.rect.centerx, ship1.rect.centery, (0, 150, 255), count=30)
        
        time.sleep(0.2)
    else:
        # Save game stats to analytics before resetting
        acc = stats.get_accuracy()
        survival = stats.get_survival_time()
        # Log to file for streamlit dashboard
        save_manager = stats.ai_settings.save_manager
        save_manager.append_analytics(ai_settings.current_profile, stats.score, acc, stats.kills, survival)

        stats.game_active = False
        stats.game_paused = False
        stats.menu_state = "game_over"
        pygame.mouse.set_visible(True)
        sound_manager.stop_music()


# --------------------------------------------------
# RENDER & DRAW FUNCTIONS
# --------------------------------------------------
def update_screen(ai_settings, screen, stats, sb, particles, play_button, settings_button,
                  back_button, coop_button, gesture_button, lang_button, cv_controller,
                  ship1, ship2, aliens, boss_group, bullets, alien_bullets, drones):
    """Clears and renders all visual frames based on menu state."""
    # 1. Draw starfield background parallax
    particles.draw_background(screen)

    # 2. Draw elements in playing state
    if stats.game_active and not stats.game_paused:
        # Draw player bullets
        for bullet in bullets.sprites():
            bullet.draw_bullet()
            
        # Draw alien bullets
        for ab in alien_bullets.sprites():
            ab.draw_bullet()

        # Emit thruster flame particles
        if random.random() < 0.7:
            particles.create_thruster_trail(ship1.rect.centerx, ship1.rect.bottom)
            if ai_settings.local_coop:
                particles.create_thruster_trail(ship2.rect.centerx, ship2.rect.bottom)

        # Draw player ships
        ship1.blitme()
        if ai_settings.local_coop:
            ship2.blitme()

        # Draw fleet aliens
        aliens.draw(screen)
        
        # Draw Boss if active
        if boss_group:
            boss_group.draw(screen)
            # Draw boss drones
            drones.draw(screen)
            # Draw health HUD
            boss_group.sprites()[0].draw_boss_ui()

        # Draw stars particles foreground
        particles.draw_foreground(screen)

        # Render Scoreboard overlays
        sb.show_score()
        
        # Render mini OpenCV hand tracking overlay
        if ai_settings.gesture_control:
            cam_surface = cv_controller.get_webcam_surface()
            if cam_surface:
                # Blit cam feed on top-left corner
                screen.blit(cam_surface, (15, 60))

    # 3. Draw Menus
    else:
        # Draw menu screen panels
        draw_menu_overlays(ai_settings, screen, stats, play_button, settings_button,
                           back_button, coop_button, gesture_button, lang_button,
                           ship1, aliens)

    pygame.display.flip()


def draw_menu_overlays(ai_settings, screen, stats, play_button, settings_button,
                       back_button, coop_button, gesture_button, lang_button,
                       ship, aliens):
    """Draws Start, Settings, Pause, and Game Over layout panels."""
    screen_rect = screen.get_rect()
    lang_texts = ai_settings.texts[ai_settings.language]
    
    # Text fonts
    font_large = pygame.font.SysFont(None, 72, bold=True)
    font_small = pygame.font.SysFont(None, 24)
    
    if stats.menu_state == "main":
        # Draw clean game title
        title_surf = font_large.render("ALIEN INVASION AI", True, (0, 255, 255))
        title_rect = title_surf.get_rect(centerx=screen_rect.centerx, centery=200)
        screen.blit(title_surf, title_rect)
        
        # Draw instructions tutorial
        tut_surf = font_small.render(lang_texts["tutorial"], True, (150, 170, 190))
        tut_rect = tut_surf.get_rect(centerx=screen_rect.centerx, bottom=screen_rect.bottom - 40)
        screen.blit(tut_surf, tut_rect)
        
        # Draw buttons
        play_button.draw_button()
        settings_button.draw_button()
        
    elif stats.menu_state == "settings":
        # Draw settings header
        header_surf = font_large.render(lang_texts["settings"].upper(), True, (0, 255, 255))
        header_rect = header_surf.get_rect(centerx=screen_rect.centerx, centery=150)
        screen.blit(header_surf, header_rect)
        
        # Draw settings panel buttons
        coop_button.draw_button()
        gesture_button.draw_button()
        lang_button.draw_button()
        back_button.draw_button()
        
    elif stats.menu_state == "game_over":
        # Draw big red game over
        go_surf = font_large.render(lang_texts["game_over"], True, (255, 50, 50))
        go_rect = go_surf.get_rect(centerx=screen_rect.centerx, centery=screen_rect.centery - 50)
        screen.blit(go_surf, go_rect)
        
        # Sub-instruction: Press R to restart
        restart_surf = font_small.render(lang_texts["restart"], True, (200, 220, 240))
        restart_rect = restart_surf.get_rect(centerx=screen_rect.centerx, centery=screen_rect.centery + 30)
        screen.blit(restart_surf, restart_rect)
        
        # Click Play button to go back to main menu
        play_button.prep_msg(lang_texts["play"])
        play_button.draw_button()
        
    elif stats.game_paused:
        # Translucent black dim surface
        dim_surf = pygame.Surface(screen_rect.size, pygame.SRCALPHA)
        dim_surf.fill((0, 0, 0, 180))
        screen.blit(dim_surf, (0, 0))
        
        # Draw PAUSE title
        pause_surf = font_large.render(lang_texts["resume"].upper(), True, (255, 255, 255))
        pause_rect = pause_surf.get_rect(centerx=screen_rect.centerx, centery=screen_rect.centery - 100)
        screen.blit(pause_surf, pause_rect)
        
        # Resume button (reuse play button overlay)
        play_button.prep_msg(lang_texts["resume"])
        play_button.draw_button()




  

