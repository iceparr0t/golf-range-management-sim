"""Core ECS components for the Golf Range Management Sim."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Tuple, List
from src import constants


class WorkerState(Enum):
    """Enum representing the possible states of a worker agent."""
    IDLE = auto()
    MOVING = auto()
    BUSY = auto()
    NEEDS_REST = auto()


class GolferState(Enum):
    """Enum representing the possible states of a golfer agent."""
    ENTERING = auto()
    PAYING = auto()
    HITTING = auto()
    LEAVING = auto()
    SECONDARY_PURCHASE = auto()


class GolferSkill(Enum):
    """Enum representing golfer skill/experience level."""
    BEGINNER = auto()
    INTERMEDIATE = auto()
    PRO = auto()


class ZoneType(Enum):
    """Enum representing types of functional zones."""
    HITTING_BAY = auto()
    PRO_SHOP = auto()
    DRIVING_RANGE = auto()
    BREAKROOM = auto()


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
    z_index: int = 0


@dataclass
class Worker:
    """Component for entities that act as workers in the simulation."""
    state: WorkerState = WorkerState.IDLE


@dataclass
class Fatigue:
    """Component for tracking worker fatigue level."""
    level: float = 0.0


@dataclass
class WorkerSkill:
    """Component for tracking worker skill level and experience."""
    level: int = 1
    experience: float = 0.0


@dataclass
class Golfer:
    """Component for entities that act as golfers in the simulation."""
    state: GolferState = GolferState.ENTERING
    skill: GolferSkill = GolferSkill.BEGINNER


@dataclass
class GolferNeeds:
    """Component for tracking golfer secondary needs."""
    thirst: float = 0.0
    purchased_secondary: bool = False


@dataclass
class UsageTimer:
    """Component for tracking remaining time for a service (e.g., hitting balls)."""
    remaining: int


@dataclass
class BallPile:
    """Component for tracking accumulated balls at a hitting bay."""
    count: int = 0
    max_capacity: int = constants.BALL_PILE_MAX


@dataclass(frozen=True)
class Task:
    """Component for entities that have an active target to move towards."""
    target_x: int
    target_y: int
    reach: int = 0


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


@dataclass(frozen=True)
class SelectionStart:
    """Component tagging the start position of a rectangular selection."""
    pos: Position

@dataclass
class Treasury:
    """Component for tracking financial balance."""
    balance: int = 0
    bucket_price: int = 15
    premium_price: int = 50


@dataclass
class MessageLog:
    """Component for storing a sequence of UI event messages."""
    messages: List[str]


@dataclass
class SatisfactionTracker:
    """Component for tracking cumulative golfer satisfaction ratings."""
    total_rating: float = 0.0
    total_golfers: int = 0


@dataclass
class SimulationState:
    """Component for tracking simulation runtime state (pause, speed)."""
    paused: bool = False
    speed: float = 1.0


class TransactionType(Enum):
    """Enum representing types of Pro Shop transactions."""
    BALLS = auto()
    PREMIUM = auto()


class BuildMode(Enum):
    """Enum representing current building mode."""
    HITTING_BAY_MAT = auto()
    HITTING_BAY_GRASS = auto()
    COUNTER = auto()
    BREAKROOM = auto()
    PLACEABLE = auto()
    DRIVING_RANGE = auto()


class PlaceableType(Enum):
    """Enum representing types of placeable objects."""
    BALL_DISPENSER = auto()
    BALL_WASHER = auto()
    BENCH = auto()


@dataclass
class FloatingIndicator:
    """Component for short-lived visual glyphs above entities/positions."""
    duration: int # ticks remaining


@dataclass
class PendingTransaction:
    """Component tagging an entity waiting to process a transaction."""
    transaction_type: TransactionType = TransactionType.BALLS


@dataclass
class CounterDuty:
    """Component tagging a task for a worker to staff a counter."""


@dataclass
class Counter:
    """Component for counter objects within a Pro Shop."""


@dataclass
class Placeable:
    """Component for placeable facility objects."""
    placeable_type: PlaceableType
    operational: bool = True
    ball_count: int = 50
    max_balls: int = 50
    condition: float = 100.0


class Selected:
    """Tag component for entities currently selected by the player."""


class TurfType(Enum):
    """Enum representing the type of turf on a tile."""
    MAT = auto()
    GRASS = auto()


class TurfState(Enum):
    """Enum representing the growth or maintenance state of turf."""
    DIRT = auto()
    SPROUT = auto()
    MATURE = auto()



@dataclass
class Turf:
    """Component for storing turf information on a tile."""
    turf_type: TurfType
    state: TurfState = TurfState.DIRT
    health: int = constants.MAX_TURF_CONDITION
    wear: int = 0
    last_tick: int = 0


def get_rectangle_coords(start: Position, end: Position) -> List[Tuple[int, int]]:
    """Generate all (x, y) coordinates within a rectangle.

    Args:
        start: One corner of the rectangle.
        end: The opposite corner of the rectangle.

    Returns:
        A list of (x, y) tuples covering the rectangular area.
    """
    x1, x2 = min(start.x, end.x), max(start.x, end.x)
    y1, y2 = min(start.y, end.y), max(start.y, end.y)
    
    return [
        (x, y)
        for x in range(x1, x2 + 1)
        for y in range(y1, y2 + 1)
    ]

@dataclass
class GameOver:
    """Component indicating game over state with final stats."""
    tick: int = 0
    golfers_served: int = 0
    final_balance: int = 0
    avg_satisfaction: float = 0.0
