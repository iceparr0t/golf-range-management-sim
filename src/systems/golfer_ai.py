"""Systems for NPC golfer AI and spawning."""

import random
import tcod.ecs
from src.components import core

class GolferSpawnSystem:
    """System responsible for periodic creation of NPC golfers."""

    def __init__(self, interval: int = 100):
        """Initialize the spawner.

        Args:
            interval: Number of ticks between spawn attempts.
        """
        self.interval = interval
        self.ticks_until_spawn = interval

    def update(self, world: tcod.ecs.World) -> None:
        """Attempt to spawn a golfer.

        Args:
            world: The TCOD ECS world.
        """
        self.ticks_until_spawn -= 1
        
        if self.ticks_until_spawn <= 0:
            self._spawn_golfer(world)
            self.ticks_until_spawn = self.interval

    def _spawn_golfer(self, world: tcod.ecs.World) -> None:
        """Create a new golfer entity at the map edge.

        Args:
            world: The TCOD ECS world.
        """
        golfer = world.new_entity()
        # Spawn at left edge (x=0) at a random y
        y = random.randint(5, 45)
        golfer.components[core.Position] = core.Position(x=0, y=y)
        golfer.components[core.Renderable] = core.Renderable(
            char="G", color=(255, 255, 255), z_index=15
        )
        golfer.tags.add("golfer")
