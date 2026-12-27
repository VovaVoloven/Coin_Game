from enum import Enum, auto

class Phase(Enum):
    CALM    = auto()
    WARNING = auto()
    HOT     = auto()
class Oven:
    
    PHASES = list(Phase)
    
    DURATIONS: dict[Phase, float] = {
        Phase.CALM:    30.0,
        Phase.WARNING: 3.0,
        Phase.HOT:     3.0
    }
    
    def __init__(self) -> None:
        self.phase: Phase = Phase.CALM
        self.time_left: float = self.DURATIONS[Phase.CALM]
        
    def update(self, dt: float) -> None:
        self.time_left = max(0, self.time_left - dt)
        self.progress_phase(self.time_left)
        
    def progress_phase(self) -> None:
        if not self.time_left:
            next_phase = self.PHASES[(self.PHASES.index(self.phase) + 1) % len(self.PHASES)]
            self.phase = next_phase
            self.time_left = self.DURATIONS[next_phase]
