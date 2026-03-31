"""Core ECS components for the Golf Range Management Sim."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Tuple

class WorkerState(Enum):
    """Enum representing the possible states of a worker agent."""
    IDLE = auto()
    MOVING = auto()
    BUSY = auto()

class ZoneType(Enum):
    """Enum representing types of functional zones."""
    HITTING_BAY = auto()
    PRO_SHOP = auto()
    DRIVING_RANGE = auto()
    MAINTENANCE = auto()

@dataclass(frozen=True)
class Position:
    """Component for storing (x, y) coordinates of an entity."""
    x: int
    y: int

@dataclass(frozen=True)
class Renderable:
    """Component for storing visual representation data."""
    char: str
    color: Tuple[int, int, int]

@dataclass
class Worker:
    """Component for entities that act as workers in the simulation."""
    state: WorkerState = WorkerState.IDLE

@dataclass(frozen=True)
class Task:
    """Component for entities that have an active target to move towards."""
    target_x: int
    target_y: int

@dataclass(frozen=True)
class Zone:
    """Component identifying an entity as part of a specific functional zone."""
    zone_type: ZoneType

@dataclass
class BuildingSite:
    """Component for entities currently under construction."""
    progress: int
    effort: int

    @property
    def is_complete(self) -> bool:
        """Return True if progress has reached or exceeded effort."""
        return self.progress >= self.effort
