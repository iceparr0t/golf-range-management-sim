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
            elif golfer.state == core.GolferState.PAYING:
                self._handle_paying(world, entity)
            # HITTING and LEAVING will be handled in subsequent updates

    def _handle_entering(self, world: tcod.ecs.World, entity: tcod.ecs.Entity) -> None:
        """Direct newly entered golfers to a payment area."""
        if core.Task in entity.components:
            return

        payment_areas = list(world.Q.all_of(tags=["payment_area"]))
        if not payment_areas:
            return
            
        target = payment_areas[0]
        target_pos = target.components[core.Position]
        
        entity.components[core.Task] = core.Task(
            target_x=target_pos.x,
            target_y=target_pos.y,
            reach=0
        )

    def _handle_paying(self, world: tcod.ecs.World, entity: tcod.ecs.Entity) -> None:
        """Direct paid golfers to a hitting bay."""
        if core.Task in entity.components:
            return

        # Find available Hitting Bays
        bays = list(world.Q.all_of(components=[core.Position, core.Zone]).none_of(tags=["occupied"]))
        hitting_bays = [b for b in bays if b.components[core.Zone].zone_type == core.ZoneType.HITTING_BAY]
        
        if not hitting_bays:
            return
            
        # For now, just pick the first available bay
        target = hitting_bays[0]
        target_pos = target.components[core.Position]
        
        entity.components[core.Task] = core.Task(
            target_x=target_pos.x,
            target_y=target_pos.y,
            reach=0
        )
        entity.components[core.Golfer].state = core.GolferState.HITTING
        target.tags.add("occupied")

class EconomySystem:
    """System responsible for processing financial transactions."""

    def update(self, world: tcod.ecs.World) -> None:
        """Process payments for golfers at payment areas.

        Args:
            world: The TCOD ECS world.
        """
        # Get treasury (guaranteed to exist on manager)
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        treasury = manager.components[core.Treasury]
        
        payment_areas = {}
        for area in world.Q.all_of(components=[core.Position], tags=["payment_area"]):
            pos = area.components[core.Position]
            payment_areas[(pos.x, pos.y)] = area

        for entity in world.Q.all_of(components=[core.Position, core.Golfer]).none_of(tags=["paid"]):
            pos = entity.components[core.Position]
            if (pos.x, pos.y) in payment_areas:
                treasury.balance += 10
                entity.tags.add("paid")
                entity.components[core.Golfer].state = core.GolferState.PAYING
                if core.Task in entity.components:
                    del entity.components[core.Task]

class SessionSystem:
    """System responsible for managing time-limited activities."""

    def update(self, world: tcod.ecs.World) -> None:
        """Process active session timers.

        Args:
            world: The TCOD ECS world.
        """
        for entity in world.Q.all_of(components=[core.Position, core.Golfer]):
            golfer = entity.components[core.Golfer]
            
            if golfer.state == core.GolferState.HITTING:
                # Initialize timer if it doesn't exist
                if core.UsageTimer not in entity.components:
                    entity.components[core.UsageTimer] = core.UsageTimer(remaining=100)
                
                # Check if they are at their target bay before ticking? 
                # For now, simple countdown.
                timer = entity.components[core.UsageTimer]
                if timer.remaining > 0:
                    entity.components[core.UsageTimer] = core.UsageTimer(remaining=timer.remaining - 1)
                else:
                    # Session complete
                    golfer.state = core.GolferState.LEAVING
                    if core.UsageTimer in entity.components:
                        del entity.components[core.UsageTimer]
                    
                    # Release the bay
                    pos = entity.components[core.Position]
                    # Find the bay at this position and un-occupy it
                    # (This is a simplified lookup)
                    for bay in world.Q.all_of(components=[core.Position, core.Zone], tags=["occupied"]):
                        if bay.components[core.Position] == pos:
                            bay.tags.remove("occupied")
                            break
