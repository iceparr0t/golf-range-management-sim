import tcod.ecs
from typing import Tuple, Optional, Set

# Position component: (x, y)
Position = ("pos", Tuple[int, int])

# Identity component: GOLFER, STAFF, BUILDING, etc.
class Identity:
    GOLFER = "GOLFER"
    STAFF = "STAFF"
    BUILDING = "BUILDING"
    SITE = "SITE"  # Construction site

IdentityComponent = ("identity", str)

# Name component: str
Name = ("name", str)

# Area: Set of absolute (x,y) coordinates
Area = ("area", Set[Tuple[int, int]])

# Turf Health: float (0.0 to 1.0)
Turf = ("turf", float)

# Type/Identity: STAFF, BUILDING, GOLFER, etc.
BuildingProgress = ("progress", Tuple[int, int])

# Active Task: (Type, Target_Entity) - Set on the Worker
ActiveTask = ("active_task", Optional[Tuple[str, tcod.ecs.Entity]])

# Task Definition: (Type, Target_Entity) - Set on the Target/Site
TaskDefinition = ("task_def", Tuple[str, tcod.ecs.Entity])

# Renderable: (Char, Color)
Renderable = ("render", Tuple[str, Tuple[int, int, int]])

# Layer: int (Higher rendered last)
Layer = ("layer", int)

# Tags
UNASSIGNED = "tag_unassigned"

# Relations
# ChildOf: relation from tile to facility
ChildOf = "relation_child_of"
