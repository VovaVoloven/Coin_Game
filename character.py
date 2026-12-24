import pygame
import settings
from typing import Final


class Character(pygame.sprite.Sprite):

    START_MAX_SPEED : Final = 800.0
    MIN_SPEED       : Final = 400.0
    START_THRUST    : Final = 200.0
    DAMPING         : Final = 6.0
    
    DRAIN_WHEN_FULL  : Final = 3
    DRAIN_WHEN_EMPTY : Final = 9
    START_SUGAR_RUSH  : Final = 50
    
    MAX_SUGAR_RUSH   : Final = 100
    MIN_SUGAR_RUSH   : Final = 0
    
    def __init__(self):
        super().__init__()
        skin_path = settings.SKINS[settings.selected_skin]
        self.image = pygame.image.load(skin_path).convert_alpha()
        self.rect  = self.image.get_rect()
        
        self.sugar_rush = self.START_SUGAR_RUSH
        
        self.drain_rate = self.DRAIN_WHEN_FULL
        
        w, h = settings.WINDOW_DIMENSIONS

        self.pos = pygame.math.Vector2(
            (w - self.rect.width) / 2,
            (h - self.rect.height) / 2
        )
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

        # Movement & physics parameters
        self.max_speed   = self.START_MAX_SPEED        # px/sec high cap
        self.min_speed   = self.MIN_SPEED              # px/sec low cap
        self.base_speed  = self.MIN_SPEED              # px/sec minimum when input begins
        self.thrust      = self.START_THRUST           # px/sec² base acceleration
        self.vel         = pygame.math.Vector2(0, 0)   # current velocity (px/sec)
        self.damping     = self.DAMPING                # per second (exponential braking)


        # Movement bounds
        self.max_x = w - self.rect.width
        self.max_y = h - self.rect.height

    def add_speed(self, base_speed_gain, max_speed_gain, thrust_gain):
        """Called on coin pickup: permanently improve speed and acceleration."""
        # 1) Raise your base take‑off speed so you see an instant jump
        self.base_speed = max(self.min_speed, min(self.base_speed + base_speed_gain, self.max_speed))
        # 2) Raise your max_speed so you can go faster overall
        self.max_speed = max(self.min_speed, self.max_speed + max_speed_gain)
        # 3) Raise your thrust so future acceleration is quicker
        self.thrust += thrust_gain
        
    def change_sugar_rush(self, delta):
        """Add delta to the sugar rush, within its limits. Use a negative delta to lower it."""
        self.sugar_rush = max(self.MIN_SUGAR_RUSH, min(self.MAX_SUGAR_RUSH, self.sugar_rush + delta))
        
    def multiply_speed(self, base_speed_mul, max_speed_mul, thrust_mul):
        """
        Scale base speed, max speed and thrust by their own multipliers.
        A multiplier of 0.6 removes 40%. Neither speed can fall below
        min_speed.
        """
        self.base_speed = max(self.min_speed, min(base_speed_mul*self.base_speed, self.max_speed))
        self.max_speed = max(self.min_speed, max_speed_mul*self.max_speed)
        self.thrust = thrust_mul*self.thrust
        

    def update(self, dt):
        """Call each frame with dt = seconds since last frame."""
        drain_slope = (self.DRAIN_WHEN_FULL - self.DRAIN_WHEN_EMPTY)/self.MAX_SUGAR_RUSH
        self.drain_rate = self.DRAIN_WHEN_EMPTY + drain_slope * self.sugar_rush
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

            # 2) Compute desired speed:
            #    - Start at base_speed
            #    - Add acceleration * dt
            #    - Clamp to max_speed
            speed = max(self.vel.length(), self.base_speed)
            speed = min(self.max_speed, speed + self.thrust * dt)

            # 3) Snap velocity to exactly that speed along input direction
            self.vel = input_dir * speed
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
