"""System for assigning available tasks to idle workers."""

import tcod.ecs
from src.components import core
from src import constants

class TaskAssignmentSystem:
    """System responsible for finding unassigned work and giving it to idle staff."""

    def update(self, world: tcod.ecs.World) -> None:
        """Pair idle workers with incomplete, unassigned building sites.

        Args:
            world: The TCOD ECS world containing entities to process.
        """
        # 1. Find workers available for reassignment
        # 1a. Cleanup workers who reached base
        for worker in world.Q.all_of(components=[core.Worker, core.Position, core.Task]):
            pos = worker.components[core.Position]
            task = worker.components[core.Task]
            if pos.x == constants.BASE_POS_X and pos.y == constants.BASE_POS_Y and task.target_x == constants.BASE_POS_X and task.target_y == constants.BASE_POS_Y:
                # Arrived at base, no longer need the return task
                del worker.components[core.Task]
                worker.components[core.Worker].state = core.WorkerState.IDLE

        # 1b. Truly idle workers (no Task)
        idle_workers = list(
            world.Q.all_of(components=[core.Worker, core.Fatigue]).none_of(components=[core.Task])
        )
        idle_workers = [w for w in idle_workers if w.components[core.Worker].state != core.WorkerState.NEEDS_REST]
        
        # 1b. Workers on CounterDuty (can be pulled away for building)
        duty_workers = list(
            world.Q.all_of(components=[core.Worker, core.CounterDuty, core.Task])
        )

        # 2. Find all incomplete, unassigned building tasks
        unassigned_tasks = []
        for entity in world.Q.all_of(components=[core.Position, core.BuildingSite]).none_of(tags=["assigned"]):
            if not entity.components[core.BuildingSite].is_complete:
                unassigned_tasks.append(entity)

        # 3. Handle reassignment for building tasks (High Priority)
        # Pull from idle workers first, then duty workers
        available_for_building = idle_workers + duty_workers
        
        for worker, entity in zip(available_for_building, unassigned_tasks):
            # If pulling from duty, cleanup the counter
            if core.CounterDuty in worker.components:
                task = worker.components[core.Task]
                # Find the counter this worker was assigned to
                for counter in world.Q.all_of(components=[core.Position, core.Counter], tags=["assigned"]):
                    c_pos = counter.components[core.Position]
                    # Worker stands at y-1
                    if c_pos.x == task.target_x and c_pos.y == task.target_y + 1:
                        counter.tags.remove("assigned")
                        if "staffed" in counter.tags:
                            counter.tags.remove("staffed")
                        break
                del worker.components[core.CounterDuty]
                # Task will be overwritten below

            target_pos = entity.components[core.Position]
            worker.components[core.Task] = core.Task(
                target_x=target_pos.x, 
                target_y=target_pos.y,
                reach=1
            )
            entity.tags.add("assigned")
            worker.components[core.Worker].state = core.WorkerState.MOVING
            
            # Remove from relevant lists
            if worker in idle_workers:
                idle_workers.remove(worker)
            elif worker in duty_workers:
                duty_workers.remove(worker)

        # 4. Find unstaffed counters in operational shops
        unstaffed_counters = []
        for counter in world.Q.all_of(components=[core.Position, core.Counter]).none_of(tags=["assigned"]):
            # Check if this counter is on an operational pro-shop tile
            pos = counter.components[core.Position]
            is_operational = False
            for shop_tile in world.Q.all_of(components=[core.Position, core.Zone], tags=["operational"]):
                s_pos = shop_tile.components[core.Position]
                if s_pos.x == pos.x and s_pos.y == pos.y:
                    is_operational = True
                    break
            
            if is_operational:
                if core.BuildingSite not in counter.components or counter.components[core.BuildingSite].is_complete:
                    unstaffed_counters.append(counter)

        # 5. Pair remaining idle workers with counters (Low Priority)
        for worker, counter in zip(list(idle_workers), unstaffed_counters):
            target_pos = counter.components[core.Position]
            worker.components[core.Task] = core.Task(
                target_x=target_pos.x, 
                target_y=target_pos.y - 1,
                reach=0
            )
            worker.components[core.CounterDuty] = core.CounterDuty()
            counter.tags.add("assigned")
            worker.components[core.Worker].state = core.WorkerState.MOVING
            idle_workers.remove(worker)

        # 6. Remaining idle workers return to base
        for worker in idle_workers:
            pos = worker.components[core.Position]
            # Only if not already at base
            if pos.x != constants.BASE_POS_X or pos.y != constants.BASE_POS_Y:
                worker.components[core.Task] = core.Task(
                    target_x=constants.BASE_POS_X,
                    target_y=constants.BASE_POS_Y,
                    reach=0
                )
                worker.components[core.Worker].state = core.WorkerState.MOVING


class SelectionSystem:
    """System responsible for identifying the entity under the player's cursor."""

    def update(self, world: tcod.ecs.World) -> None:
        """Find the entity at the cursor's position and tag it as Selected.

        Args:
            world: The TCOD ECS world.
        """
        # 1. Clear current selection
        for entity in world.Q.all_of(components=[core.Selected]):
            del entity.components[core.Selected]

        # 2. Get cursor position
        cursor_list = list(world.Q.all_of(tags=["cursor"]))
        if not cursor_list:
            return
        cursor = cursor_list[0]
        pos = cursor.components[core.Position]

        # 3. Find entity at position (excluding cursor itself and manager)
        # We look for the "top-most" entity (highest z_index)
        candidates = []
        for entity in world.Q.all_of(components=[core.Position, core.Renderable]).none_of(tags=["cursor", "manager"]):
            e_pos = entity.components[core.Position]
            if e_pos.x == pos.x and e_pos.y == pos.y:
                candidates.append(entity)

        if not candidates:
            return

        # Sort by z_index descending
        candidates.sort(key=lambda e: e.components[core.Renderable].z_index, reverse=True)
        
        # Tag the winner
        candidates[0].components[core.Selected] = core.Selected()
