from typing import NamedTuple
from enum import Enum, auto
import settings

class Phase(Enum):
    CALM    = auto()
    WARNING = auto()
    HOT     = auto()
    
class PhaseRules(NamedTuple):
    duration:      float
    wanted_sugars: int

class Oven:
    """A room that heats up again and again, and melts the sugar into caramel."""
    PHASES = list(Phase)
    
    PHASE_RULES: dict[Phase, PhaseRules] = {
        Phase.CALM:    PhaseRules(10.0, 5),
        Phase.WARNING: PhaseRules(3.0, 0),
        Phase.HOT:     PhaseRules(5.0, 0)
    }
    
    def __init__(self) -> None:
        self.phase: Phase = Phase.CALM
        self.time_left: float = self.PHASE_RULES[Phase.CALM].duration
        
    @property
    def wanted_sugars(self) -> int:
        return self.PHASE_RULES[self.phase].wanted_sugars
        
    @property
    def hotness(self) -> float:
        """How hot the room is: 0 in the calm, rising to 1 during the warning, 1 while hot."""
        if self.phase == Phase.WARNING:
            strength = (self.PHASE_RULES[Phase.WARNING].duration-self.time_left)/self.PHASE_RULES[Phase.WARNING].duration
            return strength
        elif self.phase == Phase.HOT:
            return 1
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
