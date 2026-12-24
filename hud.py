from pygame import Surface
from pygame.font import SysFont, Font
from typing import NamedTuple
from character import Character
from objective import ObjectiveManager
import settings

class Row(NamedTuple):
    key:      str
    text:     str
    colour:   tuple[int, int, int]
    debug:    bool = False

class HUD:
    def __init__(self):
        self.font:  Font = SysFont('Arial', 24)
        self._last: dict[str, str] = {}
        self._surf: dict[str, Surface]= {}

    def draw(self, screen: Surface, debug: bool, player: Character) -> None:
        """
        Draw the score, best and health, plus the debug lines if debug is on.

        The rows are rebuilt every frame so their values are live. A row is
        only rendered again when its text changes.
        """
        pos_y             = 10 
        best              = max(settings.points, settings.high_score)
        current_speed     = player.vel.length()
        current_objective = ObjectiveManager.get_current_objective()
        
        
        rows = [
            Row("points",        f"Score: {settings.points}",            (255, 255, 255)),
            Row("best",          f"Best: {best}",                        (251,  84,  43)),
            Row("health",        f"Health:{settings.health}",            (255,   0,   0)),
        ]
        
        
        if current_objective is not None:
            text = "Objective Completed!" if current_objective.completed else current_objective.description
            colour = (170,255,170) if current_objective.completed else (255,255,255)
            objective_row = Row("objective", text, colour)
            rows.append(objective_row)
        
        rows.extend([
            Row("current_speed", f"Current Speed:{current_speed:.1f}",   (204, 204, 204), debug=True),
            Row("thrust",        f"Thrust:{player.thrust:.1f}",          (204, 204, 204), debug=True),
            Row("base_speed",    f"Base Speed:{player.base_speed:.1f}",  (204, 204, 204), debug=True),
            Row("max_speed",     f"Max Speed:{player.max_speed:.1f}",    (204, 204, 204), debug=True),
            Row("sugar_rush",    f"Sugar Rush:{player.sugar_rush:.1f}",  (204, 204, 204), debug=True),
            Row("drain_rate",    f"Drain Rate:{player.drain_rate:.1f}",  (204, 204, 204), debug=True)
            ]
        )
        
        for row in rows:

            if row.debug and not debug:
                continue
            if row.text != self._last.get(row.key, None):
                self._surf[row.key] = self.font.render(row.text, True, row.colour)
                self._last[row.key] = row.text
                
            screen.blit(self._surf[row.key], (10, pos_y))
            pos_y += 30
