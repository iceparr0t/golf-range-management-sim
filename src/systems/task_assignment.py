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
