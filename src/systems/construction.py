"""System for handling building progress on construction sites."""

import tcod.ecs
from src.components import core

class ConstructionSystem:
    """System responsible for incrementing progress on BuildingSite entities."""

    def update(self, world: tcod.ecs.World) -> None:
        """Update progress for all building sites with workers present.

        Args:
            world: The TCOD ECS world containing entities to update.
        """
        # Find all workers currently at a position
        worker_positions = {}
        for worker in world.Q.all_of(components=[core.Position, core.Worker]):
            pos = worker.components[core.Position]
            worker_positions[(pos.x, pos.y)] = worker

        # Check each building site
        for site in world.Q.all_of(components=[core.Position, core.BuildingSite]):
            pos = site.components[core.Position]
            
            # If a worker is at the site's position, increment progress
            if (pos.x, pos.y) in worker_positions:
                site_comp = site.components[core.BuildingSite]
                if not site_comp.is_complete:
                    # Update progress
                    new_site_comp = core.BuildingSite(
                        progress=site_comp.progress + 1,
                        effort=site_comp.effort
                    )
                    site.components[core.BuildingSite] = new_site_comp
                    
                    # Update worker state if they are working
                    worker = worker_positions[(pos.x, pos.y)]
                    worker.components[core.Worker].state = core.WorkerState.BUSY
