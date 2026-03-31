"""Core ECS components for the Golf Range Management Sim."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Tuple

class WorkerState(Enum):
    """Enum representing the possible states of a worker agent."""
    IDLE = auto()
    MOVING = auto()
    BUSY = auto()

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
