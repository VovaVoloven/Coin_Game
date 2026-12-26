from pygame import Surface
import settings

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
