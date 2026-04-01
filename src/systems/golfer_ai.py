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
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.ENTERING)
        golfer.tags.add("golfer")

class GolferAISystem:
    """System responsible for managing golfer state transitions and navigation."""

    def update(self, world: tcod.ecs.World) -> None:
        """Process all golfer agents.

        Args:
            world: The TCOD ECS world.
        """
        for entity in world.Q.all_of(components=[core.Position, core.Golfer]):
            golfer = entity.components[core.Golfer]
            
            if golfer.state == core.GolferState.ENTERING:
                self._handle_entering(world, entity)
            # Other states (PAYING, HITTING, LEAVING) will be handled in subsequent tasks

    def _handle_entering(self, world: tcod.ecs.World, entity: tcod.ecs.Entity) -> None:
        """Direct newly entered golfers to a payment area."""
        # Only assign task if they don't have one
        if core.Task in entity.components:
            return

        # Find nearest payment area
        payment_areas = list(world.Q.all_of(tags=["payment_area"]))
        if not payment_areas:
            return
            
        # For now, just pick the first one
        target = payment_areas[0]
        target_pos = target.components[core.Position]
        
        entity.components[core.Task] = core.Task(
            target_x=target_pos.x,
            target_y=target_pos.y,
            reach=0 # Must stand on it to pay? Or adjacent? Spec says "at a Pro-Shop"
        )

class EconomySystem:
    """System responsible for processing financial transactions."""

    def update(self, world: tcod.ecs.World) -> None:
        """Process payments for golfers at payment areas.

        Args:
            world: The TCOD ECS world.
        """
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        treasury = manager.components[core.Treasury]
        
        # Find all payment areas
        payment_areas = {}
        for area in world.Q.all_of(components=[core.Position], tags=["payment_area"]):
            pos = area.components[core.Position]
            payment_areas[(pos.x, pos.y)] = area

        # Check for golfers at these areas who haven't paid yet
        for entity in world.Q.all_of(components=[core.Position, core.Golfer]).none_of(tags=["paid"]):
            pos = entity.components[core.Position]
            if (pos.x, pos.y) in payment_areas:
                # Process payment
                treasury.balance += 10 # 10 per bucket
                entity.tags.add("paid")
                entity.components[core.Golfer].state = core.GolferState.PAYING
                # Task should be removed? Or AI system moves them to next state?
                # Let's say AI system detects "paid" tag and moves to HITTING
