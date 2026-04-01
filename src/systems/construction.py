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
        # Find all workers currently with a Task
        workers = list(world.Q.all_of(components=[core.Position, core.Worker, core.Task]))

        # Check each building site
        for site in world.Q.all_of(components=[core.Position, core.BuildingSite]):
            site_pos = site.components[core.Position]
            site_comp = site.components[core.BuildingSite]
            
            # Look for a worker assigned to this site who is within reach
            worker_found = False
            for worker in workers:
                if core.Task not in worker.components:
                    continue
                task = worker.components[core.Task]
                # Is this worker assigned to this specific site?
                if task.target_x == site_pos.x and task.target_y == site_pos.y:
                    worker_pos = worker.components[core.Position]
                    # Is the worker within reach (distance <= task.reach)?
                    distance = max(abs(worker_pos.x - site_pos.x), abs(worker_pos.y - site_pos.y))
                    
                    if distance <= task.reach:
                        worker_found = True
                        if not site_comp.is_complete:
                            # Update progress
                            new_site_comp = core.BuildingSite(
                                progress=site_comp.progress + 1,
                                effort=site_comp.effort
                            )
                            site.components[core.BuildingSite] = new_site_comp
                            
                            # Update worker state
                            worker.components[core.Worker].state = core.WorkerState.BUSY
                        else:
                            # Site is complete.
                            # If it's a Pro-Shop, tag it as a payment area
                            if core.Zone in site.components and site.components[core.Zone].zone_type == core.ZoneType.PRO_SHOP:
                                site.tags.add("payment_area")

                            # Release the worker.
                            del worker.components[core.Task]
                            worker.components[core.Worker].state = core.WorkerState.IDLE
                        
                        break # Only one worker per site for now
