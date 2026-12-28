from character import Character
import pygame
import random
import settings


class Obstacle(pygame.sprite.Sprite):
    ICON_KEY = None   # subclass must set

    def __init__(self, position=None):
        super().__init__()
        assert self.ICON_KEY, "ICON_KEY must be set in subclass"
        icon_path = settings.ICONS[self.ICON_KEY]
        self.image = pygame.image.load(icon_path).convert_alpha()
        self.rect  = self.image.get_rect()
        if position:
            self.rect.topleft = position
            
    @classmethod
    def spawn(cls, all_sprites, target_group,
              position=None, max_attempts=20, inflate_px=10, **kwargs):
        """
        Universal spawn: extra kwargs passed to __init__.
        If position is None, attempts random placement.
        """
        sw, sh = settings.WINDOW_DIMENSIONS
        # helper to actually construct and add
        def make_obj(pos):
            obj = cls(position=pos, **kwargs)
            all_sprites.add(obj)
            target_group.add(obj)
            settings.OBSTACLES.add(obj)
            return obj

        if position is not None:
            return make_obj(position)

        # random placement
        icon_path = settings.ICONS[cls.ICON_KEY]
        tmp_img   = pygame.image.load(icon_path).convert_alpha()
        w, h      = tmp_img.get_size()

        for _ in range(max_attempts):
            x = random.randint(0, sw - w)
            y = random.randint(0, sh - h)
            test = pygame.Rect(x, y, w, h).inflate(inflate_px, inflate_px)
            if any(test.colliderect(o.rect) for o in all_sprites):
                continue
            return make_obj((x, y))

        # fallback
        x = random.randint(0, sw - w)
        y = random.randint(0, sh - h)
        return make_obj((x, y))
    
    def on_collision(self, character):
        """
        Default: do nothing. Subclasses should override.
        """
        pass
    
    def add_to_groups(self, *groups):
        for g in groups:
            g.add(self)
            
class RewardMixin:
    def __init__(self, *args, **kwargs):
        # Call next in MRO (Obstacle.__init__)
        super().__init__(*args, **kwargs)
        # Number of frames before this reward becomes “active”
        self._frames_to_activate = 1

    def activate_frame(self):
        """Call once per frame in update loop to count down."""
        if self._frames_to_activate > 0:
            self._frames_to_activate -= 1

    @property
    def active(self):
        """True once the grace period has passed."""
        return self._frames_to_activate <= 0
            
            
def cut_frames(key: str, frame_size: tuple[int, int]) -> list[pygame.Surface]:
    """Load a sprite sheet and cut it into frames of frame_size, from left to right."""
    sheet_path = settings.ICONS[key]
    sheet = pygame.image.load(sheet_path).convert_alpha()
    
    w, h = frame_size
    count = sheet.get_width() // w
    frames = []
    
    for i in range(count):
        window = (i*w, 0, w, h)
        frames.append(sheet.subsurface(window))
        
    return frames
        
class Sugar(Obstacle):
    
    TARGET_GROUP = lambda: settings.SUGARS
    ICON_KEY:               str   = "sugar"
    CRUMBLE_SHEET_KEY:      str   = "sugar_crumble"
    SUGAR_MELT_SHEET_KEY:   str   = "sugar_melt"
    CRYSTAL_MELT_SHEET_KEY: str   = "crystal_melt"
    SUGAR_RUSH_GAIN:        float = 10.0
    CRYSTAL_VALUE:          int   = 5
    VALUE:                  int   = 1
    
    def __init__(self, position=None):
        super().__init__(position)

        self.sugar_crumble_frames = cut_frames(self.CRUMBLE_SHEET_KEY, self.rect.size)
        self.sugar_melt_frames    = cut_frames(self.SUGAR_MELT_SHEET_KEY, self.rect.size)
        self.crystal_melt_frames  = cut_frames(self.CRYSTAL_MELT_SHEET_KEY, self.rect.size)
        
    def update_image(self, wear_off: float, hotness: float) -> None:
        """Show the melting frame if the room is heating up, otherwise the crumbling one."""
        if hotness > 0:
            progress = hotness
            if wear_off == 1:
                frames = self.sugar_melt_frames
            else:
                frames = self.crystal_melt_frames
        else:
            frames = self.sugar_crumble_frames
            progress = wear_off
            
        last_index = len(frames) - 1
        self.image = frames[round(progress*last_index)]
        
    def burn (self) -> None:
        Caramel.spawn(settings.GAME_SPRITES, settings.CARAMELS, self.rect.topleft)
        self.kill()
        
    def on_collision(self, character: Character) -> None:
        if (character.in_super_rush):
            settings.change_points(self.CRYSTAL_VALUE)
        else:
            settings.change_points(self.VALUE)
            
        character.change_sugar_rush(self.SUGAR_RUSH_GAIN)

class Caramel(Obstacle):
    ICON_KEY: str   = "caramel"
    DAMAGE:   float = 35.0
    
    def __init__(self, position=None):
        super().__init__(position)
        self.group = settings.CARAMELS
    
    def on_collision(self, character):
        character.change_health(-self.DAMAGE)
        HealthPotion.spawn(settings.GAME_SPRITES, settings.HEALTH_POTIONS)

class HealthPotion(RewardMixin, Obstacle):
    
    ICON_KEY:     str   = "health_potion"
    HEALTH_GAIN:  float = 35.0
    TARGET_GROUP = lambda: settings.HEALTH_POTIONS
    
    def __init__(self, position=None):
        super().__init__(position)
    
    def on_collision(self, character):
        if character.health < character.max_health:
            character.change_health(self.HEALTH_GAIN)
        
class MaxHealthPotion(RewardMixin, Obstacle):
    ICON_KEY:        str   = "max_health_potion"
    MAX_HEALTH_GAIN: int   = 35
    TARGET_GROUP = lambda: settings.MAX_HEALTH_POTIONS
    
    def __init__(self, position=None):
        super().__init__(position)
    
    def on_collision(self, character):
        character.change_max_health(self.MAX_HEALTH_GAIN)
        character.change_health(character.max_health - character.health)
        
class ReduceSpeedPotion(RewardMixin, Obstacle):
    
    TARGET_GROUP = lambda: settings.REDUCE_SPEED_POTIONS
    ICON_KEY:        str   = "reduce_speed_potion"
    SUGAR_RUSH_DROP: int   = 30
    
    def __init__(self, position=None):
        super().__init__(position)
    
    def on_collision(self, character):
        character.change_sugar_rush(-self.SUGAR_RUSH_DROP)

class Chest(Obstacle):
    ICON_KEY = 'chest'
    TARGET_GROUP = lambda: settings.CHESTS
    
    def __init__(self, position=None, reward_specs=()):
        super().__init__(position)
        # reward_specs is an iterable of (RewardClass, count)
        self.reward_specs = reward_specs

    def on_collision(self, character):
        import math
        cx, cy  = self.rect.center

        # Flatten specs into individual reward entries
        rewards = []
        for RewardCls, count in self.reward_specs:
            rewards.extend([RewardCls] * count)

        n      = len(rewards)
        radius = 50

        for i, RewardCls in enumerate(rewards):
            angle = (2 * math.pi * i) / n if n > 0 else 0
            dx    = math.cos(angle) * radius
            dy    = math.sin(angle) * radius
            pos   = (round(cx + dx), round(cy + dy))

            # Look up its target group
            target_group = RewardCls.TARGET_GROUP()
            RewardCls.spawn(
                settings.GAME_SPRITES,
                target_group,
                position=pos
            )



class Button(pygame.sprite.Sprite):
    def __init__(self, icon_key, pos, action=None):
        super().__init__()
        icon_path = settings.ICONS[icon_key]
        self.image = pygame.image.load(icon_path).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
        self.action = action

    def add_to_groups(self, *groups):
        for g in groups:
            g.add(self)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and self.rect.collidepoint(event.pos):
            if self.action:
                self.action()
                