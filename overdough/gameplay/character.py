import pygame
import overdough.settings as settings

class Character(pygame.sprite.Sprite):
    
    START_HEALTH:            int   = 100
    MIN_HEALTH:              int   = 0

    MAX_SPEED:               float = 1400.0
    MIN_SPEED:               float = 400.0
    ACCELERATION:            float = 6000.0
    DAMPING:                 float = 15.0
    
    DRAIN_FACTOR_STILL:      float = 0.25
    DRAIN_FACTOR_MOVING:     float = 1.0
    DRAIN_WHEN_FULL:         int   = 3
    DRAIN_WHEN_EMPTY:        int   = 9
    START_SUGAR_RUSH:        int   = 50
    
    MAX_SUGAR_RUSH:          int   = 100
    MIN_SUGAR_RUSH:          int   = 0
    
    SUPER_RUSH_LEVEL:        int   = 75
    SUPER_RUSH_EXIT_LEVEL:   int   = 65
    SUPER_RUSH_COOLDOWN:     float = 10.0
    COOLDOWN_PENALTY:        float = 1.0
    
    DANGER_DAMAGE_RATE:      float = 20.0
    OVERDOSE_LEVEL:          int   = 95
    WITHDRAWAL_LEVEL:        int   = 0
    
    
    def __init__(self):
        super().__init__()
        skin_path  = settings.SKINS[settings.selected_skin]
        self.image = pygame.image.load(skin_path).convert_alpha()
        self.rect  = self.image.get_rect()
        
        self.max_health = self.START_HEALTH
        self.health     = self.START_HEALTH
        
        self.sugar_rush = self.START_SUGAR_RUSH
        self.drain_rate = self.DRAIN_WHEN_FULL
        
        self.cooldown_left = 0
        self.in_super_rush = False
        
        w, h = settings.WINDOW_DIMENSIONS

        self.pos = pygame.math.Vector2(
            (w - self.rect.width) / 2,
            (h - self.rect.height) / 2
        )
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

        # Movement & physics parameters
        self.vel     = pygame.math.Vector2(0, 0) # current velocity (px/sec)
        self.damping = self.DAMPING              # per second (exponential braking)


        # Movement bounds
        self.max_x = w - self.rect.width
        self.max_y = h - self.rect.height

    @property
    def speed(self) -> float:
        speed_slope = (self.MAX_SPEED - self.MIN_SPEED)/self.MAX_SUGAR_RUSH
        speed = max(self.MIN_SPEED, min(self.MAX_SPEED, self.MIN_SPEED + speed_slope*self.sugar_rush))
        return speed
    
    @property
    def sugar_rush_limit(self) -> int:
        """The highest level the sugar rush can reach now. It is lower during a cooldown."""
        if self.cooldown_left == 0:
            return self.MAX_SUGAR_RUSH
        else:
            return self.SUPER_RUSH_LEVEL
        
    @property
    def super_rush_strength(self) -> float:
        """How intense the super rush is, from 0 at its end to 1 at the maximum level."""
        if not self.in_super_rush:
            return 0.0
        else:
            return (self.sugar_rush - self.SUPER_RUSH_EXIT_LEVEL) / (self.MAX_SUGAR_RUSH - self.SUPER_RUSH_EXIT_LEVEL)
        
    @property
    def super_rush_wear_off(self) -> float:
        """How far the super rush has worn off, from 0 at its starting level to 1 at its end."""
        if not self.in_super_rush:
            return 1.0
        else:
            return max (0, (self.SUPER_RUSH_LEVEL - self.sugar_rush) / (self.SUPER_RUSH_LEVEL - self.SUPER_RUSH_EXIT_LEVEL))
    
    def change_health(self, delta: float) -> None:
        """Add delta to the health, within its limits. Use a negative delta for damage."""
        self.health = max(self.MIN_HEALTH, min(self.max_health, self.health + delta))
        
    def change_max_health(self, delta: int) -> None:
        """Add delta to the maximum health. The current health stays the same."""
        self.max_health = max(self.MIN_HEALTH, self.max_health + delta)
        
    def change_sugar_rush(self, delta: float) -> None:
        """Add delta to the sugar rush, within its limits, and start or end the super rush.
        
        Use a negative delta to lower it.
        """
        self.sugar_rush = max(self.MIN_SUGAR_RUSH, min(self.sugar_rush_limit, self.sugar_rush + delta))
        
        if self.cooldown_left and self.sugar_rush >= self.sugar_rush_limit:
            self.cooldown_left += self.COOLDOWN_PENALTY

        if self.in_super_rush:
            if self.sugar_rush <= self.SUPER_RUSH_EXIT_LEVEL:
                self.in_super_rush = False
                self.cooldown_left = self.SUPER_RUSH_COOLDOWN
        elif self.sugar_rush >= self.SUPER_RUSH_LEVEL and self.cooldown_left == 0:
            self.in_super_rush = True



        
    def update_danger(self, dt: float) -> None:
        """Lower the health while the sugar rush is in a danger zone."""
        if self.sugar_rush == self.WITHDRAWAL_LEVEL or self.sugar_rush >= self.OVERDOSE_LEVEL:
            self.change_health(-self.DANGER_DAMAGE_RATE*dt)
            
    def update_cooldown(self, dt: float) -> None:
        """Count the super rush cooldown down to 0."""
        self.cooldown_left = max(0, self.cooldown_left-dt)

    def update(self, dt: float) -> None:
        """Call each frame with dt = seconds since last frame."""
        self.update_danger(dt)
        self.update_cooldown(dt)
        
        current_speed = self.vel.length()
        speed_fraction = current_speed/self.speed
            
        factor_slope = self.DRAIN_FACTOR_MOVING-self.DRAIN_FACTOR_STILL
        drain_factor = factor_slope*speed_fraction + self.DRAIN_FACTOR_STILL
        
        drain_slope = (self.DRAIN_WHEN_FULL - self.DRAIN_WHEN_EMPTY)/self.MAX_SUGAR_RUSH
        self.drain_rate = drain_factor*(self.DRAIN_WHEN_EMPTY + drain_slope * self.sugar_rush)
        drain = self.drain_rate*dt
        self.change_sugar_rush(-drain)
        
        # 1) Read and normalize input direction
        keys = pygame.key.get_pressed()
        input_dir = pygame.Vector2(
            (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT]),
            (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP]),
        )

        
        if input_dir.length_squared():
            input_dir.normalize_ip()

            # 3) Snap velocity to exactly that speed along input direction
            self.vel = self.vel.move_towards(input_dir * self.speed, self.ACCELERATION*dt)
        else:
            # 4) No input → exponential damping
            factor = max(0.0, 1.0 - self.damping * dt)
            self.vel *= factor

        # 5) Move
        self.pos += self.vel * dt

        # 6) Clamp to screen + zero velocity on edges
        if self.pos.x < 0:
            self.pos.x = 0
            self.vel.x = 0
        elif self.pos.x > self.max_x:
            self.pos.x = self.max_x
            self.vel.x = 0

        if self.pos.y < 0:
            self.pos.y = 0
            self.vel.y = 0
        elif self.pos.y > self.max_y:
            self.pos.y = self.max_y
            self.vel.y = 0

        # 7) Update rect
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

    def add_to_groups(self, *groups):
        for g in groups:
            g.add(self)
