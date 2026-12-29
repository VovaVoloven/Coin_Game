from overdough.gameplay.effects import Glow, GlowColours
from pygame  import Surface, Color
from typing  import NamedTuple
from enum    import Enum, auto
import overdough.settings as settings
import pygame

class Phase(Enum):
    CALM    = auto()
    WARNING = auto()
    HOT     = auto()
    COOLING = auto()
    
class PhaseRules(NamedTuple):
    duration:      float
    wanted_sugars: int

class Oven:
    """A room that heats up again and again, and melts the sugar into caramel."""
    PHASES = list(Phase)
    YELLOW = Color(255, 228, 37)
    RED    = Color(255, 37, 37)
    
    BACKGROUND_KEY: str = "oven"
    
    PHASE_RULES: dict[Phase, PhaseRules] = {
        Phase.CALM:    PhaseRules(duration=10.0, wanted_sugars=5),
        Phase.WARNING: PhaseRules(duration=3.0,  wanted_sugars=0),
        Phase.HOT:     PhaseRules(duration=5.0,  wanted_sugars=0),
        Phase.COOLING: PhaseRules(duration=1.0,  wanted_sugars=0)
    }
    
    def __init__(self) -> None:
        self.phase: Phase = Phase.CALM
        self.time_left: float = self.PHASE_RULES[Phase.CALM].duration
        self.glow = Glow(GlowColours(self.YELLOW, self.RED))
        background_path = settings.BACKGROUNDS[self.BACKGROUND_KEY]
        self.background = pygame.image.load(background_path).convert()
        
    @property
    def wanted_sugars(self) -> int:
        return self.PHASE_RULES[self.phase].wanted_sugars
        
    @property
    def hotness(self) -> float:
        """How hot the room is, from 0 to 1: rises in the warning, stays at 1 while hot, falls while cooling."""
        if self.phase == Phase.WARNING:
            return (self.PHASE_RULES[Phase.WARNING].duration-self.time_left)/self.PHASE_RULES[Phase.WARNING].duration
        elif self.phase == Phase.HOT:
            return 1
        elif self.phase == Phase.COOLING:
            return self.time_left/self.PHASE_RULES[Phase.COOLING].duration
        else:
            return 0
    
    def update(self, dt: float) -> None:
        self.time_left = max(0, self.time_left - dt)
        self.progress_phase()
        
    def progress_phase(self) -> None:
        if not self.time_left:
            next_phase = self.PHASES[(self.PHASES.index(self.phase) + 1) % len(self.PHASES)]
            if next_phase == Phase.HOT:
                for sugar in settings.SUGARS:
                    sugar.burn()
            elif next_phase == Phase.CALM:
                for caramel in settings.CARAMELS:
                    caramel.kill()
                    
            self.phase = next_phase
            self.time_left = self.PHASE_RULES[next_phase].duration
            
    def draw_glow(self, screen: Surface) -> None:
        self.glow.draw(screen, self.hotness)
