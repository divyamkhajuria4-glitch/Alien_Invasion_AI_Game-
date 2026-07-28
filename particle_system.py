import pygame
import random
import math

class Particle:
    """Represents a single glowing particle."""
    def __init__(self, x, y, dx, dy, color, size, lifetime, decay_rate=1.0):
        self.x = float(x)
        self.y = float(y)
        self.dx = dx
        self.dy = dy
        self.color = list(color)  # [R, G, B]
        self.size = size
        self.max_lifetime = lifetime
        self.lifetime = lifetime
        self.decay_rate = decay_rate

    def update(self):
        """Move the particle and decay its lifetime and size."""
        self.x += self.dx
        self.y += self.dy
        self.lifetime -= self.decay_rate
        # Shrink size slightly over time
        if self.lifetime > 0:
            self.size = max(0.5, self.size * (self.lifetime / self.max_lifetime))

    def draw(self, screen):
        """Draw the particle as a small circle or square."""
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        alpha = max(0, min(255, alpha))
        
        # Draw particle surface with alpha if supported, else draw simple circle
        try:
            s = pygame.Surface((int(self.size * 2), int(self.size * 2)), pygame.SRCALPHA)
            pygame.draw.circle(s, (self.color[0], self.color[1], self.color[2], alpha), (int(self.size), int(self.size)), int(self.size))
            screen.blit(s, (int(self.x - self.size), int(self.y - self.size)))
        except:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), int(self.size))

class Star:
    """Represents a scrolling star in the background."""
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.x = random.randint(0, screen_width)
        self.y = random.randint(0, screen_height)
        
        # Parallax depth: 1 = far (slow), 2 = mid, 3 = near (fast)
        self.depth = random.randint(1, 3)
        self.speed = self.depth * 0.5
        self.size = self.depth
        
        # Far stars are dimmer, near stars are brighter
        brightness = min(255, 50 + self.depth * 60)
        self.color = (brightness, brightness, min(255, brightness + random.randint(10, 40)))

    def update(self):
        """Scroll down the screen. Wrap around if reaching bottom."""
        self.y += self.speed
        if self.y > self.screen_height:
            self.y = 0
            self.x = random.randint(0, self.screen_width)

    def draw(self, screen):
        """Draw the star."""
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), int(self.size))

class ParticleSystem:
    """Manages all particles, stars, and explosion effects."""
    def __init__(self, ai_settings):
        self.settings = ai_settings
        self.particles = []
        self.stars = [Star(ai_settings.screen_width, ai_settings.screen_height) for _ in range(120)]

    def update(self):
        """Update stars and particles. Remove dead particles."""
        # Update background stars
        for star in self.stars:
            star.update()

        # Update active particles
        for particle in self.particles[:]:
            particle.update()
            if particle.lifetime <= 0:
                self.particles.remove(particle)

    def draw_background(self, screen):
        """Draw the background stars."""
        screen.fill(self.settings.bg_color)
        for star in self.stars:
            star.draw(screen)

    def draw_foreground(self, screen):
        """Draw all particles on top of other game objects."""
        for particle in self.particles:
            particle.draw(screen)

    def create_explosion(self, x, y, color=(255, 100, 50), count=25):
        """Create a burst of radial explosion particles."""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1.0, 5.0)
            dx = math.cos(angle) * speed
            dy = math.sin(angle) * speed
            
            # Select size, lifetime, and slightly randomized color
            size = random.uniform(2.0, 5.0)
            lifetime = random.uniform(15.0, 35.0)
            
            r = min(255, max(0, color[0] + random.randint(-30, 30)))
            g = min(255, max(0, color[1] + random.randint(-30, 30)))
            b = min(255, max(0, color[2] + random.randint(-30, 30)))
            
            p = Particle(x, y, dx, dy, (r, g, b), size, lifetime)
            self.particles.append(p)

    def create_thruster_trail(self, x, y, ship_direction=0):
        """Create a trail behind player ship thrusters."""
        # 1-2 particles per frame
        for _ in range(random.randint(1, 2)):
            dx = random.uniform(-0.5, 0.5)
            # Emit downwards
            dy = random.uniform(2.0, 4.0)
            
            # Thruster colors: Orange, Yellow, Red
            colors = [(255, 120, 0), (255, 200, 0), (255, 50, 0)]
            color = random.choice(colors)
            size = random.uniform(1.5, 3.5)
            lifetime = random.uniform(10.0, 20.0)
            
            # Position just below ship
            p = Particle(x, y, dx, dy, color, size, lifetime)
            self.particles.append(p)
            
    def create_bullet_spark(self, x, y, color=(0, 255, 255)):
        """Create mini sparks when bullets collide or fire."""
        for _ in range(5):
            dx = random.uniform(-1.5, 1.5)
            dy = random.uniform(-1.5, 1.5)
            size = random.uniform(1.0, 2.0)
            lifetime = random.uniform(5.0, 12.0)
            p = Particle(x, y, dx, dy, color, size, lifetime)
            self.particles.append(p)
