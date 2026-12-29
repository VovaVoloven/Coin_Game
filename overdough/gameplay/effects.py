from pygame import Surface, Color
from typing import NamedTuple
import pygame
import overdough.settings as settings

class Flash:
    """A white flash over the whole screen that fades out."""
    DURATION: float                = 0.6
    WHITE:    tuple[int, int, int] = (255, 255, 255)
    
    def __init__(self):
        self.surface = Surface(settings.WINDOW_DIMENSIONS)
        self.surface.fill(self.WHITE)
        self.surface.set_alpha(0)
        
        self.time_left = 0
        
    def start(self) -> None:
        self.time_left = self.DURATION
    
    def update (self, dt: float) -> None:
        self.time_left = max(0, self.time_left-dt)
        
    def draw (self, screen: Surface) -> None:
        if self.time_left:
            self.surface.set_alpha(255 * self.time_left / self.DURATION)
            screen.blit(self.surface, (0, 0))
            
class ColourFilter:
    """A pink tint over the game that gets stronger with the super rush."""
    MAGENTA_PINK: tuple[int, int, int] = (255, 70, 170)
    MAX_OPACITY:  int                  = 110
    
    def __init__(self) -> None:
        self.surface = Surface(settings.WINDOW_DIMENSIONS)
        self.surface.fill(self.MAGENTA_PINK)
        self.surface.set_alpha(0)
        
    def draw(self, screen: Surface, strength: float) -> None:
        self.surface.set_alpha(strength*self.MAX_OPACITY)
        screen.blit(self.surface, (0, 0))
        
class GlowColours(NamedTuple):
    start_colour: Color
    end_colour:   Color
        
class Glow:
    DEFAULT_WIDTH:     int = 100
    DEFAULT_THICKNESS: int = 4
    MAX_OPACITY:       int = 180

    def __init__(self, colours: GlowColours, thickness: int = DEFAULT_THICKNESS) -> None:
        self.surface    = Surface(settings.WINDOW_DIMENSIONS, pygame.SRCALPHA)
        self.colours    = colours
        self.thickness  = thickness
        self.width      = self.DEFAULT_WIDTH
        self.line_count = self.width//self.thickness
    
    def draw(self, screen: Surface, strength: float) -> None:
        colour   = self.colours.start_colour.lerp(self.colours.end_colour, strength)
        
        for i in range(self.line_count):
            alpha    = strength*(self.MAX_OPACITY-(i*(self.MAX_OPACITY/self.line_count)))
            offset   = i*self.thickness
            position = (offset, offset)
            colour.a = round(alpha)
            size     = (settings.WINDOW_WIDTH - 2 * offset, settings.WINDOW_HEIGHT - 2 * offset)
            pygame.draw.rect(self.surface, colour, (*position, *size), self.thickness)
        screen.blit(self.surface, (0, 0))
