class Settings:
    ## A class to store all settings for alien invasions.
    def __init__(self): ## intializes the game's settings.
        
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_color = (10, 10, 18)  # Beautiful dark space background
        
        # Ship settings
        self.ship_speed_factor = 4.0
        self.ship_limit = 3
        
        # Bullet settings
        self.bullet_speed_factor = 6.0
        self.bullet_width = 4
        self.bullet_height = 15
        self.bullet_color = (0, 255, 255)  # Cyan glowing bullet
        self.bullets_allowed = 5
        
        # Alien Bullet settings
        self.alien_bullet_speed_factor = 3.0
        self.alien_bullet_color = (255, 50, 50)  # Red alien bullet
        self.alien_bullets_allowed = 4
        
        # Alien general settings
        self.fleet_drop_speed = 8
        self.fleet_direction = 1  # 1 = right, -1 = left
        
        # Multi-Alien properties
        self.alien_types = {
            'normal': {'speed': 1.0, 'points': 50, 'color': (0, 180, 255), 'health': 1},
            'fast': {'speed': 2.0, 'points': 100, 'color': (50, 255, 50), 'health': 1},
            'flying': {'speed': 1.5, 'points': 150, 'color': (255, 50, 255), 'health': 1},
            'boss': {'speed': 0.8, 'points': 1000, 'color': (255, 200, 0), 'health': 10}
        }
        
        # How quickly the game speeds up 
        self.speedup_scale = 1.1
        self.score_scale = 1.5
        
        # Audio Settings
        self.sound_enabled = True
        self.sfx_volume = 0.5
        self.music_volume = 0.4
        
        # Game modes / settings
        self.gesture_control = False
        self.local_coop = False
        self.multiplayer_lan = False
        self.is_client = False
        self.server_ip = "127.0.0.1"
        self.server_port = 50007
        
        # Profile
        self.current_profile = "Pilot 1"
        self.developer_name = "Divyam Khajuria"
        
        # Power-ups config
        self.powerup_drop_chance = 0.25  # 25% chance of dropping on alien defeat
        self.powerup_speed = 2.0
        self.powerup_duration_shield = 5000  # 5 seconds shield
        self.powerup_duration_triple = 6000  # 6 seconds triple shot
        self.powerup_duration_slow = 5000  # 5 seconds slow motion

        
        # Localization
        self.language = "en"
        self.texts = {
            "en": {
                "play": "Play Game",
                "settings": "Settings",
                "resume": "Resume",
                "game_over": "GAME OVER",
                "restart": "Press R to Restart",
                "boss_health": "BOSS HEALTH",
                "coop": "Co-op Mode",
                "gesture": "Gesture Control",
                "tutorial": "Tutorial: Arrow Keys / WASD to Move, Space / Left Shift to Shoot. ESC to Pause.",
                "controls_title": "CONTROLS",
                "volume": "SFX Volume",
                "lang_label": "Language",
                "profile_label": "Profile",
                "back": "Back",
                "diff_label": "Dynamic Difficulty",
            },
            "es": {
                "play": "Jugar",
                "settings": "Ajustes",
                "resume": "Reanudar",
                "game_over": "FIN DEL JUEGO",
                "restart": "Presiona R para reiniciar",
                "boss_health": "VIDA DEL JEFE",
                "coop": "Modo Cooperativo",
                "gesture": "Control de Gestos",
                "tutorial": "Tutorial: Flechas / WASD para mover, Espacio / Shift para disparar. ESC para Pausa.",
                "controls_title": "CONTROLES",
                "volume": "Volumen SFX",
                "lang_label": "Idioma",
                "profile_label": "Perfil",
                "back": "Volver",
                "diff_label": "Dificultad Dinámica",
            },
            "fr": {
                "play": "Jouer",
                "settings": "Paramètres",
                "resume": "Reprendre",
                "game_over": "PARTIE TERMINÉE",
                "restart": "Appuyez sur R pour recommencer",
                "boss_health": "SANTÉ DU BOSS",
                "coop": "Mode Coopératif",
                "gesture": "Contrôle Gestuel",
                "tutorial": "Tutoriel: Flèches / WASD pour bouger, Espace / Shift pour tirer. ESC pour Pause.",
                "controls_title": "COMMANDES",
                "volume": "Volume SFX",
                "lang_label": "Langue",
                "profile_label": "Profil",
                "back": "Retour",
                "diff_label": "Difficulté Dynamique",
            }
        }
        
        self.initialize_dynamic_settings()   
        
    def initialize_dynamic_settings(self):   
        """Initialize settings that change throughout the game."""
        self.ship_speed_factor = 4.0
        self.bullet_speed_factor = 6.0
        self.alien_speed_factor = 1.0
        self.fleet_direction = 1
        self.alien_points = 50
        
    def increase_speed(self):
        """Increase speed settings and alien point values."""
        self.ship_speed_factor *= self.speedup_scale
        self.bullet_speed_factor *= self.speedup_scale
        self.alien_speed_factor *= self.speedup_scale
        self.alien_points = int(self.alien_points * self.score_scale)