from pygame import Surface
from pygame.font import Font
from typing import NamedTuple
from overdough.gameplay.character import Character
from overdough.gameplay.objective import ObjectiveManager
from overdough.gameplay.oven import Oven
import overdough.settings as settings
import pygame
import math

class Row(NamedTuple):
    key:      str
    text:     str
    colour:   tuple[int, int, int]
    debug:    bool = False
    
class Position(NamedTuple):
    x:   int
    y:   int

class HUD:
    PANEL_KEY: str      = "hud_panel"
    FONT_KEY:      str      = "hud_font"
    FONT_SIZE:     int      = 20
    ROW_STEP:      int      = 24
    FIRST_ROW_POS: Position = Position(26, 22)
    PANEL_POS:     Position = Position(10, 10)
    
    def __init__(self):
        font_path                      = settings.FONTS[self.FONT_KEY]
        panel_path                 = settings.HUD_IMAGES[self.PANEL_KEY]
        
        self.font:  Font               = Font(font_path, self.FONT_SIZE)
        self.panel: Surface            = pygame.image.load(panel_path).convert_alpha()
        self._last: dict[str, str]     = {}
        self._surf: dict[str, Surface] = {}

    def draw(self, screen: Surface, debug: bool, player: Character, room: Oven) -> None:
        """
        Draw the score, best, health and sugar rush, plus the debug lines if debug is on.

        The rows are rebuilt every frame so their values are live. A row is
        only rendered again when its text changes.
        """
        pos_y             = self.FIRST_ROW_POS.y 
        best              = max(settings.points, settings.high_score)
        current_speed     = player.vel.length()
        current_objective = ObjectiveManager.get_current_objective()
        
        
        rows = [
            Row("points",           f"Collected: {settings.points}",                                 (255, 255, 255)),
            Row("best",             f"Best: {best}",                                                 (251,  84,  43)),
            Row("health",           f"Health:{math.ceil(player.health)}/{player.max_health}",        (255,   0,   0)),
            Row("sugar_rush",       f"Sugar Rush:{player.sugar_rush:.1f}/{player.sugar_rush_limit}", (69, 132, 216)),
        ]
        
        
        if current_objective is not None:
            text = "Objective Completed!" if current_objective.completed else current_objective.description
            colour = (170,255,170) if current_objective.completed else (255,255,255)
            objective_row = Row("objective", text, colour)
            rows.append(objective_row)
            
        if player.cooldown_left:
            cooldown_row = Row("cooldown_left", f"Cooldown Left:{player.cooldown_left:.1f}", (204, 204, 204))
            rows.append(cooldown_row)
        
        rows.extend([
            Row("super_rush",    f"Super Rush:{player.in_super_rush}",            (195,  62, 210), debug=True),
            Row("current_speed", f"Current Speed:{current_speed:.1f}",            (204, 204, 204), debug=True),
            Row("speed",         f"Speed:{player.speed:.1f}",                     (204, 204, 204), debug=True),
            Row("max_speed",     f"Max Speed:{player.MAX_SPEED:.1f}",             (204, 204, 204), debug=True),
            Row("drain_rate",    f"Drain Rate:{player.drain_rate:.1f}",           (204, 204, 204), debug=True),
            Row("oven",          f"Oven: {room.phase.name} {room.time_left:.1f}", (204, 204, 204), debug=True)
            ]
        )
        
        screen.blit(self.panel, self.PANEL_POS)
        
        for row in rows:

            if row.debug and not debug:
                continue
            if row.text != self._last.get(row.key, None):
                self._surf[row.key] = self.font.render(row.text, False, row.colour)
                self._last[row.key] = row.text
                
            screen.blit(self._surf[row.key], (self.FIRST_ROW_POS.x, pos_y))
            pos_y += self.ROW_STEP
