
from dataclasses import dataclass, field
from typing import List, Tuple, Optional
from config import GRID_W, GRID_H
import math, random

@dataclass
class PoliceUnit:
    id: int
    x: int
    y: int
    morale: float = 0.8
    fatigue: float = 0.1
    equipment: float = 0.7
    loyalty: float = 0.9
    roe_lethal: bool = False
    roe_nonlethal: bool = True
    engaged: bool = False
    selected: bool = False
    command_delay: float = 0.0
    path: List[Tuple[int,int]] = field(default_factory=list)
    task: str = "Idle"
    hp: float = 1.0  # abstracted resilience
    resting: bool = False
    disobeying: bool = False

    def willing(self):
        # Units might disobey with low morale/loyalty
        base = (self.morale*0.6 + self.loyalty*0.4)
        return base > 0.25 and not self.disobeying

    def tick(self, dt):
        if self.resting:
            self.fatigue = max(0.0, self.fatigue - 0.05*dt)
            self.morale = min(1.0, self.morale + 0.02*dt)
        else:
            self.fatigue = min(1.0, self.fatigue + 0.01*dt)
        # Random morale drift
        self.morale = max(0.0, min(1.0, self.morale + (random.random()-0.5)*0.002))

        # Disobedience check if morale+loyalty too low
        if self.morale + self.loyalty < 0.6 and random.random()<0.005:
            self.disobeying = True
            self.task = "Hesitating"
        elif self.disobeying and random.random()<0.01:
            self.disobeying = False

    def step_path(self):
        if self.path:
            nx, ny = self.path[0]
            if (nx,ny)==(self.x,self.y):
                self.path.pop(0)
            else:
                self.x, self.y = nx, ny
                self.path.pop(0)

@dataclass
class CrowdParticle:
    # Visual-only particle sampled from crowd fields
    x: float
    y: float
    mood: float = 0.3  # peaceful..violent 0..1
    vx: float = 0.0
    vy: float = 0.0

def spawn_police(n, rng, world):
    units=[]
    city = rng.choice(world.map_data["cities"])
    for i in range(n):
        # spawn near Belgrade or chosen city HQ
        bx, by = city["x"], city["y"]
        ox = rng.randint(-3,3)
        oy = rng.randint(-3,3)
        units.append(PoliceUnit(
            id=i, x=max(0,min(GRID_W-1,bx+ox)), y=max(0,min(GRID_H-1,by+oy)),
            morale=0.7+rng.random()*0.2, fatigue=0.1+rng.random()*0.1,
            equipment=0.6+rng.random()*0.3, loyalty=0.8+rng.random()*0.15
        ))
    return units
