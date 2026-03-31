from dataclasses import dataclass
from enum import Enum, auto
from typing import Tuple

class WorkerState(Enum):
    IDLE = auto()
    MOVING = auto()
    BUSY = auto()

@dataclass(frozen=True)
class Position:
    x: int
    y: int

@dataclass(frozen=True)
class Renderable:
    char: str
    color: Tuple[int, int, int]

@dataclass
class Worker:
    state: WorkerState = WorkerState.IDLE

@dataclass(frozen=True)
class Task:
    target_x: int
    target_y: int
