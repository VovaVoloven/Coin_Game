import pygame
from pygame.font import SysFont
import settings

class HUD:
    def __init__(self):
        self.font = SysFont('Arial', 24)
        self._last = {
            'points':None,
            'high':None,
            'health':None,
            'current_speed':None,
            'base_speed':None,
            'thrust':None,
            'max_speed':None
            }
        self._surf = {}

    def draw(self, screen, debug=False, player=None):
        # Points
        if settings.points != self._last['points']:
            self._surf['points'] = self.font.render(
                f"Score: {settings.points}", True, (255,255,255)
            )
            self._last['points'] = settings.points
        # High score
        if settings.session_high != self._last['high']:
            self._surf['high'] = self.font.render(
                f"High:  {settings.session_high}", True, (255,255, 0)
            )
            self._last['high'] = settings.session_high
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
            
            screen.blit(self._surf['current_speed'], (10, 130))
            screen.blit(self._surf['thrust'], (10, 160))
            screen.blit(self._surf['base_speed'], (10, 190))
            screen.blit(self._surf['max_speed'], (10, 220))

        screen.blit(self._surf['points'], (10,10))
        screen.blit(self._surf['high'],   (10,40))
        screen.blit(self._surf['health'], (10,70))
