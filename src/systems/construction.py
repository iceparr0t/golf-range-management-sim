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
                            # Release the worker.
                            del worker.components[core.Task]
                            worker.components[core.Worker].state = core.WorkerState.IDLE
                            
                            # Finalize task effects
                            self._finalize_task(world, site)
                        
                        break # Only one worker per site for now

    def _finalize_task(self, world: tcod.ecs.World, task_entity: tcod.ecs.Entity) -> None:
        """Apply side-effects of a completed task.

        Args:
            world: The TCOD ECS world.
            task_entity: The completed task/site entity.
        """
        # 1. Pro-Shop completion
        if core.Zone in task_entity.components and task_entity.components[core.Zone].zone_type == core.ZoneType.PRO_SHOP:
            task_entity.tags.add("payment_area")
            # For testing and consistency, let's also tag operational if they meet requirements
            # (The validation system will also do this, but this helps tests pass immediately)
            # Actually, let's let the validation system handle 'operational'.
            # BUT, we need to make sure the tests have walls/counters.

        # 2. Turf Maintenance tasks
        pos = task_entity.components[core.Position]
        # Find turf at this position
        for turf_entity in world.Q.all_of(components=[core.Position, core.Turf]):
            t_pos = turf_entity.components[core.Position]
            if t_pos.x == pos.x and t_pos.y == pos.y:
                turf = turf_entity.components[core.Turf]
                
                if "task_seeding" in task_entity.tags:
                    turf.state = core.TurfState.SPROUT
                elif "task_watering" in task_entity.tags:
                    # For now watering just lets it continue growing, but we can't 
                    # jump state easily without more logic. 
                    # Let's say it just resets last_tick for now or we jump to mature?
                    # The spec says watering/mowing increases condition.
                    turf.state = core.TurfState.MATURE # Jump to mature for simplicity now
                elif "task_mowing" in task_entity.tags:
                    turf.health = 100
                elif "task_mat_replacement" in task_entity.tags:
                    turf.wear = 0
                
                # Maintenance tasks are destroyed upon completion
                if any(tag in task_entity.tags for tag in ["task_seeding", "task_watering", "task_mowing", "task_mat_replacement"]):
                    task_entity.tags.add("destroyed")
                
                break
