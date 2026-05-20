"""System for handling building progress on construction sites."""

import tcod.ecs
from src.components import core
from src import constants

class ConstructionSystem:
    """System responsible for incrementing progress on BuildingSite entities."""

    def update(self, world: tcod.ecs.World) -> None:
        """Update progress for all building sites and handle CounterDuty.

        Args:
            world: The TCOD ECS world containing entities to update.
        """
        # Map tasks to workers
        site_workers = {}
        for worker in world.Q.all_of(components=[core.Position, core.Worker, core.Task]):
            if core.Task in worker.components:
                task = worker.components[core.Task]
                site_workers[(task.target_x, task.target_y)] = worker

        # 1. Handle CounterDuty (Staffing)
        # Clear 'staffed' tags first
        for counter in world.Q.all_of(components=[core.Counter]):
            if "staffed" in counter.tags:
                counter.tags.remove("staffed")

        for worker in world.Q.all_of(components=[core.Worker, core.CounterDuty, core.Position]):
            # If they have arrived at their task position
            if core.Task in worker.components:
                task = worker.components[core.Task]
                pos = worker.components[core.Position]
                if pos.x == task.target_x and pos.y == task.target_y:
                    worker.components[core.Worker].state = core.WorkerState.BUSY
                    # Tag the counter at this position OR adjacent (since worker stands behind)
                    for counter in world.Q.all_of(components=[core.Position, core.Counter]):
                        c_pos = counter.components[core.Position]
                        # Counter is at y+1 relative to worker standing behind it
                        if c_pos.x == pos.x and c_pos.y == pos.y + 1:
                            counter.tags.add("staffed")
                            break
        
        # 2. Check each building site
        for site in world.Q.all_of(components=[core.Position, core.BuildingSite]):
            if site.components[core.BuildingSite].is_complete:
                continue

            site_pos = site.components[core.Position]
            site_comp = site.components[core.BuildingSite]
            
            # Find a worker for this site
            worker = site_workers.get((site_pos.x, site_pos.y))
            if worker and core.Task in worker.components:
                worker_pos = worker.components[core.Position]
                dist = max(abs(worker_pos.x - site_pos.x), abs(worker_pos.y - site_pos.y))
                task = worker.components[core.Task]
                
                if dist <= task.reach:
                    # Valid worker at site
                    worker.components[core.Worker].state = core.WorkerState.BUSY
                    site_comp.progress += 1
                    # Apply skill bonus
                    if core.WorkerSkill in worker.components:
                        skill_level = worker.components[core.WorkerSkill].level
                        bonus = (skill_level - 1) * constants.CONSTRUCTION_BONUS_PER_LEVEL
                        site_comp.progress += bonus
                    
                    if site_comp.is_complete:
                        # Site just finished
                        del worker.components[core.Task]
                        worker.components[core.Worker].state = core.WorkerState.IDLE
                        self._finalize_task(world, site, worker)

    def _finalize_task(self, world: tcod.ecs.World, task_entity: tcod.ecs.Entity, worker: tcod.ecs.Entity = None) -> None:
        """Apply side-effects of a completed task.

        Args:
            world: The TCOD ECS world.
            task_entity: The completed task/site entity.
        """
        # 1. Pro-Shop completion
        if core.Zone in task_entity.components and task_entity.components[core.Zone].zone_type == core.ZoneType.PRO_SHOP:
            task_entity.tags.add("payment_area")

        # 2. Counter completion
        if core.Counter in task_entity.components:
            if core.Renderable in task_entity.components:
                rend = task_entity.components[core.Renderable]
                task_entity.components[core.Renderable] = core.Renderable(
                    char="C",
                    color=(200, 200, 0),
                    z_index=rend.z_index
                )

        # 3. Turf Maintenance tasks
        pos = task_entity.components[core.Position]
        # Find turf at this position
        for turf_entity in world.Q.all_of(components=[core.Position, core.Turf]):
            t_pos = turf_entity.components[core.Position]
            if t_pos.x == pos.x and t_pos.y == pos.y:
                turf = turf_entity.components[core.Turf]
                
                if "task_seeding" in task_entity.tags:
                    turf.state = core.TurfState.SPROUT
                elif "task_watering" in task_entity.tags:
                    turf.state = core.TurfState.MATURE 
                elif "task_mowing" in task_entity.tags:
                    turf.health = constants.MAX_TURF_CONDITION
                elif "task_mat_replacement" in task_entity.tags:
                    turf.wear = 0
                
                # Maintenance tasks are destroyed upon completion
                if any(tag in task_entity.tags for tag in ["task_seeding", "task_watering", "task_mowing", "task_mat_replacement", "task_repair_washer"]):
                    task_entity.tags.add("destroyed")
                
                break

        # 4. Washer repair completion
        if "task_repair_washer" in task_entity.tags:
            for washer in world.Q.all_of(components=[core.Position, core.Placeable]):
                w_pos = washer.components[core.Position]
                if w_pos.x == pos.x and w_pos.y == pos.y:
                    w = washer.components[core.Placeable]
                    if w.placeable_type == core.PlaceableType.BALL_WASHER:
                        w.condition = 100.0
                        w.operational = True
                    break
            task_entity.tags.add("destroyed")
        
        # Award XP to worker upon task completion
        if worker and core.WorkerSkill in worker.components:
            skill = worker.components[core.WorkerSkill]
            skill.experience += constants.XP_PER_TASK
            # Check for level-up
            while skill.experience >= constants.XP_PER_LEVEL and skill.level < constants.SKILL_MAX_LEVEL:
                skill.experience -= constants.XP_PER_LEVEL
                skill.level += 1
                # Log level-up message
                manager = list(world.Q.all_of(tags=["manager"]))[0]
                if core.MessageLog in manager.components:
                    manager.components[core.MessageLog].messages.append(
                        f"Worker reached skill level {skill.level}!"
                    )
