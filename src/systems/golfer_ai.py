"""Systems for NPC golfer AI and spawning."""

import random
import tcod.ecs
from src.components import core
from src import constants


class GolferSpawnSystem:
    """System responsible for periodic creation of NPC golfers."""

    def __init__(self, interval: int = constants.GOLFER_SPAWN_INTERVAL):
        """Initialize the spawner.

        Args:
            interval: Number of ticks between spawn attempts.
        """
        self.interval = interval
        self.ticks_until_spawn = interval

    def get_adjusted_interval(self, world: tcod.ecs.World, base_interval: int) -> int:
        """Adjust spawn interval based on average satisfaction.

        High satisfaction → more frequent spawns (lower interval).
        Low satisfaction → less frequent spawns (higher interval).

        Args:
            world: The ECS world.
            base_interval: The base spawn interval.

        Returns:
            The adjusted spawn interval.
        """
        manager_list = list(world.Q.all_of(tags=["manager"]))
        if not manager_list:
            return base_interval

        manager = manager_list[0]

        if core.SatisfactionTracker not in manager.components:
            return base_interval

        tracker = manager.components[core.SatisfactionTracker]
        if tracker.total_golfers == 0:
            return base_interval

        avg_rating = tracker.total_rating / tracker.total_golfers

        # Rating is 0-80 scale. Target ~40 is "good".
        # At avg 40, use base. Above 40 = shorter interval, below 40 = longer.
        # Clamp adjustment to 0.5x-2.0x of base interval.
        if avg_rating >= 40:
            multiplier = max(0.5, 1.0 - ((avg_rating - 40) / 100))
        else:
            multiplier = min(2.0, 1.0 + ((40 - avg_rating) / 40))

        return max(10, int(base_interval * multiplier))

    def update(self, world: tcod.ecs.World) -> None:
        """Attempt to spawn a golfer with satisfaction-adjusted interval.

        Args:
            world: The TCOD ECS world.
        """
        self.ticks_until_spawn -= 1

        adjusted = self.get_adjusted_interval(world, self.interval)

        if self.ticks_until_spawn <= 0:
            self._spawn_golfer(world)
            self.ticks_until_spawn = adjusted

    def _spawn_golfer(self, world: tcod.ecs.World) -> None:
        """Create a new golfer entity at the map edge.

        Args:
            world: The TCOD ECS world.
        """
        golfer = world.new_entity()
        # Spawn at left edge (x=0) at a random y
        y = random.randint(5, 45)

        # Determine golfer skill with weighted distribution
        roll = random.random()
        if roll < 0.50:
            skill = core.GolferSkill.BEGINNER
        elif roll < 0.85:
            skill = core.GolferSkill.INTERMEDIATE
        else:
            skill = core.GolferSkill.PRO

        # Color map based on skill level
        color_map = {
            core.GolferSkill.BEGINNER: (255, 255, 255),
            core.GolferSkill.INTERMEDIATE: (255, 255, 0),
            core.GolferSkill.PRO: (255, 215, 0),
        }

        golfer.components[core.Position] = core.Position(x=0, y=y)
        golfer.components[core.Renderable] = core.Renderable(
            char="G", color=color_map[skill], z_index=15
        )
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.ENTERING, skill=skill)
        golfer.components[core.GolferNeeds] = core.GolferNeeds(thirst=random.randint(0, 100))
        golfer.tags.add("golfer")


class GolferAISystem:
    """System responsible for managing golfer state transitions and navigation."""

    def update(self, world: tcod.ecs.World) -> None:
        """Process all golfer agents.

        Args:
            world: The TCOD ECS world.
        """
        # Exclude entities marked for destruction
        for entity in world.Q.all_of(components=[core.Position, core.Golfer]).none_of(tags=["destroyed"]):
            golfer = entity.components[core.Golfer]
            
            if golfer.state == core.GolferState.ENTERING:
                self._handle_entering(world, entity)
            elif golfer.state == core.GolferState.PAYING:
                self._handle_paying(world, entity)
            elif golfer.state == core.GolferState.HITTING:
                self._handle_hitting(world, entity)
            elif golfer.state == core.GolferState.LEAVING:
                self._handle_leaving(world, entity)

    def _handle_entering(self, world: tcod.ecs.World, entity: tcod.ecs.Entity) -> None:
        """Direct newly entered golfers to a counter for payment.

        Args:
            world: The TCOD ECS world.
            entity: The golfer entity to update.
        """
        if core.Task in entity.components:
            return

        # NEW: Check if there are any USABLE bays first
        # A bay is usable if it is not occupied AND has no active maintenance tasks
        # First, find all entities with maintenance tags
        maintenance_positions = set()
        for t in world.Q.all_of(components=[core.Position]).any_of(tags=["task_seeding", "task_watering", "task_mowing", "task_mat_replacement"]):
            p = t.components[core.Position]
            maintenance_positions.add((p.x, p.y))

        bays = list(world.Q.all_of(components=[core.Position, core.Zone]).none_of(tags=["occupied"]))
        hitting_bays = [b for b in bays if b.components[core.Zone].zone_type in (core.ZoneType.HITTING_BAY, core.ZoneType.DRIVING_RANGE)]
        
        usable_bays = []
        for bay in hitting_bays:
            # Check if under construction or maintenance
            if core.BuildingSite in bay.components and not bay.components[core.BuildingSite].is_complete:
                continue
            
            pos = bay.components[core.Position]
            if (pos.x, pos.y) in maintenance_positions:
                continue

            if core.Turf in bay.components:
                turf = bay.components[core.Turf]
                if turf.turf_type == core.TurfType.GRASS and turf.state != core.TurfState.MATURE:
                    continue
            usable_bays.append(bay)

        if not usable_bays:
            if core.MessageLog in list(world.Q.all_of(tags=["manager"]))[0].components:
                log = list(world.Q.all_of(tags=["manager"]))[0].components[core.MessageLog]
                msg = "Prospective golfer waiting for an available hitting bay..."
                if not log.messages or log.messages[-1] != msg:
                    log.messages.append(msg)
            return # No reason to buy balls if no bays are available

        # Find counters in operational Pro-Shops
        counters = []
        for counter in world.Q.all_of(components=[core.Position, core.Counter]):
            pos = counter.components[core.Position]
            # Check if this counter is on an operational pro-shop tile
            is_operational = False
            for shop_tile in world.Q.all_of(components=[core.Position, core.Zone], tags=["operational"]):
                s_pos = shop_tile.components[core.Position]
                if s_pos.x == pos.x and s_pos.y == pos.y:
                    is_operational = True
                    break
            
            if is_operational:
                counters.append(counter)
        
        if not counters:
            return
            
        target = counters[0]
        target_pos = target.components[core.Position]
        
        # Stand in front of counter (y+1)
        entity.components[core.Task] = core.Task(
            target_x=target_pos.x,
            target_y=target_pos.y + 1,
            reach=0
        )

    def _handle_paying(self, world: tcod.ecs.World, entity: tcod.ecs.Entity) -> None:
        """Direct paid golfers to a hitting bay.

        Args:
            world: The TCOD ECS world.
            entity: The golfer entity to update.
        """
        if core.Task in entity.components:
            return

        # Find maintenance positions
        maintenance_positions = set()
        for t in world.Q.all_of(components=[core.Position]).any_of(tags=["task_seeding", "task_watering", "task_mowing", "task_mat_replacement"]):
            p = t.components[core.Position]
            maintenance_positions.add((p.x, p.y))

        bays = list(world.Q.all_of(components=[core.Position, core.Zone]).none_of(tags=["occupied"]))
        hitting_bays = [b for b in bays if b.components[core.Zone].zone_type in (core.ZoneType.HITTING_BAY, core.ZoneType.DRIVING_RANGE)]
        
        # Filter by Usability (only MATURE grass or MAT, and finished/no-tasks)
        usable_bays = []
        for bay in hitting_bays:
            # Check if under construction or maintenance
            if core.BuildingSite in bay.components and not bay.components[core.BuildingSite].is_complete:
                continue
            
            pos = bay.components[core.Position]
            if (pos.x, pos.y) in maintenance_positions:
                continue

            if core.Turf in bay.components:
                turf = bay.components[core.Turf]
                if turf.turf_type == core.TurfType.GRASS and turf.state != core.TurfState.MATURE:
                    continue
            usable_bays.append(bay)

        if not usable_bays:
            if core.MessageLog in list(world.Q.all_of(tags=["manager"]))[0].components:
                log = list(world.Q.all_of(tags=["manager"]))[0].components[core.MessageLog]
                msg = "Golfer waiting for a hitting bay..."
                if not log.messages or log.messages[-1] != msg:
                    log.messages.append(msg)
            return
            
        # Score bays: Higher health / Lower wear is better
        def score_bay(bay: tcod.ecs.Entity) -> float:
            if core.Turf not in bay.components:
                return 100 # Default neutral
            turf = bay.components[core.Turf]

            # Base score from turf health/wear
            if turf.turf_type == core.TurfType.GRASS:
                base = turf.health
            else:
                base = 100 - turf.wear

            # Skill-based preference bonus
            golfer_skill = entity.components[core.Golfer].skill

            if golfer_skill == core.GolferSkill.BEGINNER:
                if turf.turf_type == core.TurfType.MAT:
                    base += 100  # Strong preference for MAT
            elif golfer_skill == core.GolferSkill.PRO:
                # Check zone type for driving range
                zone_type = bay.components.get(core.Zone, None)
                is_dr = zone_type and zone_type.zone_type == core.ZoneType.DRIVING_RANGE
                if is_dr or (turf.turf_type == core.TurfType.GRASS):
                    base += 200  # Strong preference for range/grass

            return base

        usable_bays.sort(key=score_bay, reverse=True)
        target = usable_bays[0]
        target_pos = target.components[core.Position]
        
        # Pick adjacent position (e.g., x-1)
        entity.components[core.Task] = core.Task(
            target_x=target_pos.x - 1,
            target_y=target_pos.y,
            reach=0
        )
        # Store the target tile entity as a relation for the session
        entity.relation_tag[core.UsageTimer] = target
        
        entity.components[core.Golfer].state = core.GolferState.HITTING
        target.tags.add("occupied")

    def _handle_hitting(self, world: tcod.ecs.World, entity: tcod.ecs.Entity) -> None:
        """Handle behavior while in hitting state (arrival check).

        Args:
            world: The TCOD ECS world.
            entity: The golfer entity to update.
        """
        pos = entity.components[core.Position]
        task = entity.components.get(core.Task)
        
        if task and pos.x == task.target_x and pos.y == task.target_y:
            # We have arrived. We can clear the task so the session can start
            # and the next state can assign a departure task later.
            del entity.components[core.Task]

    def _handle_leaving(self, world: tcod.ecs.World, entity: tcod.ecs.Entity) -> None:
        """Direct golfers to the exit and mark them for destruction.

        Args:
            world: The TCOD ECS world.
            entity: The golfer entity to update.
        """
        pos = entity.components[core.Position]
        
        # If at exit (x=0), mark for destruction
        if pos.x == 0:
            entity.tags.add("destroyed")
            return

        # If not moving towards exit, assign task
        if core.Task not in entity.components:
            entity.components[core.Task] = core.Task(
                target_x=0,
                target_y=pos.y,
                reach=0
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
        
        for entity in world.Q.all_of(components=[core.Position, core.Golfer]).none_of(tags=["paid", "destroyed"]):
            pos = entity.components[core.Position]
            
            # Find counter at pos.y - 1 (since golfer stands in front)
            is_at_counter = False
            target_counter = None
            for counter in world.Q.all_of(components=[core.Position, core.Counter]):
                c_pos = counter.components[core.Position]
                if c_pos.x == pos.x and c_pos.y == pos.y - 1:
                    # Check if this counter's shop is operational
                    for shop_tile in world.Q.all_of(components=[core.Position, core.Zone], tags=["operational"]):
                        s_pos = shop_tile.components[core.Position]
                        if s_pos.x == c_pos.x and s_pos.y == c_pos.y:
                            is_at_counter = True
                            target_counter = counter
                            break
                if is_at_counter:
                    break

            if is_at_counter:
                # Check for staff if it's a PREMIUM transaction
                # (For now, assume BALLS unless otherwise specified)
                trans_type = core.TransactionType.BALLS
                if core.PendingTransaction in entity.components:
                    trans_type = entity.components[core.PendingTransaction].transaction_type
                
                if trans_type == core.TransactionType.PREMIUM:
                    if "staffed" not in target_counter.tags:
                        continue # Wait for staff

                # Process Payment
                # Check if golfer is using a driving range bay (higher price)
                is_driving_range = False
                if core.UsageTimer in entity.relation_tag:
                    bay = entity.relation_tag[core.UsageTimer]
                    if core.Zone in bay.components and bay.components[core.Zone].zone_type == core.ZoneType.DRIVING_RANGE:
                        is_driving_range = True

                if is_driving_range:
                    amount = constants.DRIVING_RANGE_PRICE
                elif trans_type == core.TransactionType.BALLS:
                    amount = treasury.bucket_price
                else:
                    amount = treasury.premium_price
                treasury.balance += amount

                # Pro tipping - PRO golfers leave a tip
                if core.Golfer in entity.components:
                    golfer_comp = entity.components[core.Golfer]
                    if golfer_comp.skill == core.GolferSkill.PRO:
                        tip = random.randint(constants.PRO_TIP_MIN, constants.PRO_TIP_MAX)
                        treasury.balance += tip
                        if core.MessageLog in manager.components:
                            manager.components[core.MessageLog].messages.append(
                                f"Pro golfer tipped ${tip}!"
                            )

                entity.tags.add("paid")
                entity.components[core.Golfer].state = core.GolferState.PAYING
                
                # Spawn Floating Indicator above counter
                indicator = world.new_entity()
                indicator.components[core.Position] = core.Position(x=target_counter.components[core.Position].x, y=target_counter.components[core.Position].y)
                indicator.components[core.Renderable] = core.Renderable(char="+", color=(0, 255, 0), z_index=15)
                indicator.components[core.FloatingIndicator] = core.FloatingIndicator(duration=constants.FLOATING_INDICATOR_DURATION)
                
                # Log transaction
                if core.MessageLog in manager.components:
                    manager.components[core.MessageLog].messages.append(
                        f"Golfer paid ${amount} for {trans_type.name.lower()}."
                    )
                
                # IMPORTANT: Delete task BEFORE changing state or ensure next handler doesn't return
                if core.Task in entity.components:
                    del entity.components[core.Task]
                
                # Move to PAYING state (meaning 'I have paid and am ready to pick a bay')
                entity.components[core.Golfer].state = core.GolferState.PAYING


class SessionSystem:
    """System responsible for managing time-limited activities."""

    def update(self, world: tcod.ecs.World) -> None:
        """Process active session timers.

        Args:
            world: The TCOD ECS world.
        """
        for entity in world.Q.all_of(components=[core.Position, core.Golfer]).none_of(tags=["destroyed"]):
            golfer = entity.components[core.Golfer]
            
            if golfer.state == core.GolferState.HITTING:
                # Only tick if they have ARRIVED (no active task)
                if core.Task in entity.components:
                    continue

                if core.UsageTimer not in entity.components:
                    duration = constants.GOLFER_HITTING_DURATION
                    if core.UsageTimer in entity.relation_tag:
                        bay = entity.relation_tag[core.UsageTimer]
                        if core.Zone in bay.components and bay.components[core.Zone].zone_type == core.ZoneType.DRIVING_RANGE:
                            duration = constants.DRIVING_RANGE_DURATION

                    # Adjust duration based on golfer skill
                    skill_mult = 1.0
                    golfer_skill = entity.components[core.Golfer].skill
                    if golfer_skill == core.GolferSkill.BEGINNER:
                        skill_mult = 0.7
                    elif golfer_skill == core.GolferSkill.PRO:
                        skill_mult = 1.3
                    duration = int(duration * skill_mult)

                    entity.components[core.UsageTimer] = core.UsageTimer(remaining=duration)
                
                timer = entity.components[core.UsageTimer]
                if timer.remaining > 0:
                    timer.remaining -= 1
                else:
                    # Session complete
                    golfer.state = core.GolferState.LEAVING
                    if core.UsageTimer in entity.components:
                        del entity.components[core.UsageTimer]
                    
                    # Release the bay using relation
                    if core.UsageTimer in entity.relation_tag:
                        bay = entity.relation_tag[core.UsageTimer]
                        if "occupied" in bay.tags:
                            bay.tags.remove("occupied")
                        del entity.relation_tag[core.UsageTimer]
                    
                    # (Fallback) Release by position if relation failed
                    else:
                        pos = entity.components[core.Position]
                        for bay in world.Q.all_of(components=[core.Position, core.Zone], tags=["occupied"]):
                            # Adjacent check or same tile? 
                            # Since we moved to x-1, we look for x+1
                            b_pos = bay.components[core.Position]
                            if b_pos.x == pos.x + 1 and b_pos.y == pos.y:
                                bay.tags.remove("occupied")
                                break


def cleanup_destroyed_entities(world: tcod.ecs.World) -> None:
    """Permanently remove entities marked with the 'destroyed' tag.

    Args:
        world: The TCOD ECS world.
    """
    for entity in list(world.Q.all_of(tags=["destroyed"])):
        entity.clear()
