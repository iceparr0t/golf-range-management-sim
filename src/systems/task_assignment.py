"""System for assigning available tasks to idle workers."""

import tcod.ecs
from src.components import core

class TaskAssignmentSystem:
    """System responsible for finding unassigned work and giving it to idle staff."""

    def update(self, world: tcod.ecs.World) -> None:
        """Pair idle workers with incomplete, unassigned building sites.

        Args:
            world: The TCOD ECS world containing entities to process.
        """
        # 1. Find all idle workers (no Task component)
        idle_workers = list(
            world.Q.all_of(components=[core.Worker]).none_of(components=[core.Task])
        )
        
        if not idle_workers:
            return

        # 2. Find all incomplete, unassigned building sites
        unassigned_sites = []
        for site in world.Q.all_of(components=[core.Position, core.BuildingSite]).none_of(tags=["assigned"]):
            if not site.components[core.BuildingSite].is_complete:
                unassigned_sites.append(site)

        # 3. Pair them up
        for worker, site in zip(idle_workers, unassigned_sites):
            site_pos = site.components[core.Position]
            worker.components[core.Task] = core.Task(
                target_x=site_pos.x, 
                target_y=site_pos.y,
                reach=1
            )
            site.tags.add("assigned")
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
