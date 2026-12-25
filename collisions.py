import pygame
import settings
from game_elements import Sugar, Bomb, HealthPotion, Chest, Button

# --- Spatial Hash Implementation ---
class SpatialHash:
    def __init__(self, cell_size):
        self.cell_size = cell_size
        self.cells = {}

    def _key(self, x, y):
        return (x // self.cell_size, y // self.cell_size)

    def clear(self):
        """Empty out all buckets (call once per frame)."""
        self.cells.clear()

    def insert(self, sprite):
        """
        Add a sprite to every cell its rect overlaps.
        A sprite on a cell boundary is stored in several cells.
        """
        x0, y0 = self._key(sprite.rect.left,  sprite.rect.top)
        x1, y1 = self._key(sprite.rect.right, sprite.rect.bottom)
        for ix in range(x0, x1 + 1):
            for iy in range(y0, y1 + 1):
                self.cells.setdefault((ix, iy), []).append(sprite)

    def query(self, rect):
        """
        Return the sprites stored in the cells under the rect's four corners.

        These are candidates only, so the caller must still test for overlap.
        The rect must be no wider or taller than cell_size. Otherwise the
        cells between its corners are skipped and collisions are missed.
        """
        corners = [
            (rect.left,   rect.top),
            (rect.right,  rect.top),
            (rect.left,   rect.bottom),
            (rect.right,  rect.bottom),
        ]
        found = set()
        for x, y in corners:
            key = self._key(x, y)
            for spr in self.cells.get(key, ()):
                found.add(spr)
        return found

# Shared grid. check_collisions() resizes the cells to fit the character
# every frame, so this starting value is only a placeholder.
_grid = SpatialHash(cell_size=128)

def check_collisions(character):
    # 1) Rebuild spatial hash of all game sprites
    _grid.cell_size = max(character.rect.w, character.rect.h)
    _grid.clear()
    for spr in settings.OBSTACLES:
        _grid.insert(spr)

    # 2) Sugar collisions
    # Query nearby sprites before precise check
    candidates = _grid.query(character.rect)
    for spr in candidates:
        if hasattr(spr, '_frames_to_activate') and not spr.active:
            continue
        
        if character.rect.colliderect(spr.rect):
            spr.on_collision(character)
            spr.kill()

    # 5) Check for game over
    if character.health <= 0:
        return 'game_over'
    return 'continue'
