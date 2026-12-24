import pygame
from pygame.font import SysFont
import settings

class HUD:
    def __init__(self):
        self.font = SysFont('Arial', 24)
        self._last = {
            'points'        : None,
            'best'          : None,
            'health'        : None,
            'current_speed' : None,
            'base_speed'    : None,
            'thrust'        : None,
            'max_speed'     : None,
            'sugar_rush'    : None,
            'drain_rate'   : None
            }
        self._surf = {}

    def draw(self, screen, debug=False, player=None):
        # Best is the saved record, or this run's peak once it passes it.
        best = max(settings.high_score, settings.session_high)
            
        # Points
        if settings.points != self._last['points']:
            self._surf['points'] = self.font.render(
                f"Score: {settings.points}", True, (255,255,255)
            )
            self._last['points'] = settings.points
            
        if best != self._last['best']:
            self._surf['best'] = self.font.render(
                f"Best: {best}", True, (251, 84, 43)
            )
            self._last['best'] = best
            
        # Health
        if settings.health != self._last['health']:
            self._surf['health'] = self.font.render(
                f"Health:{settings.health}", True, (255,  0,  0)
            )
            self._last['health'] = settings.health
            
        if debug:
            current_speed = player.vel.length()
            if current_speed != self._last['current_speed']:
                self._surf['current_speed'] = self.font.render(
                    f"Current Speed:{current_speed:.1f}", True, (204, 204, 204)
                )
                self._last['current_speed'] = current_speed
                
            if player.thrust != self._last['thrust']:
                self._surf['thrust'] = self.font.render(
                    f"Thrust:{player.thrust:.1f}", True, (204, 204, 204)
                )
                self._last['thrust'] = player.thrust
            if player.base_speed != self._last['base_speed']:
                self._surf['base_speed'] = self.font.render(
                    f"Base Speed:{player.base_speed:.1f}", True, (204, 204, 204)
                )
                self._last['base_speed'] = player.base_speed
            if player.max_speed != self._last['max_speed']:
                self._surf['max_speed'] = self.font.render(
                    f"Max Speed:{player.max_speed:.1f}", True, (204, 204, 204)
                )
                self._last['max_speed'] = player.max_speed
            
            if player.sugar_rush != self._last['sugar_rush']:
                self._surf['sugar_rush'] = self.font.render(
                    f"Sugar Rush:{player.sugar_rush:.1f}", True, (204, 204, 204)
                )
                self._last['sugar_rush'] = player.sugar_rush
                
            if player.drain_rate != self._last['drain_rate']:
                self._surf['drain_rate'] = self.font.render(
                    f"Drain Level:{player.drain_rate:.1f}", True, (204, 204, 204)
                )
                self._last['drain_rate'] = player.drain_rate
            
            screen.blit(self._surf['current_speed'], (10, 130))
            screen.blit(self._surf['thrust'], (10, 160))
            screen.blit(self._surf['base_speed'], (10, 190))
            screen.blit(self._surf['max_speed'], (10, 220))
            screen.blit(self._surf['sugar_rush'], (10, 250))
            screen.blit(self._surf['drain_rate'], (10, 280))

        screen.blit(self._surf['points'], (10,10))
        screen.blit(self._surf['best'],   (10,40))
        screen.blit(self._surf['health'], (10,70))
