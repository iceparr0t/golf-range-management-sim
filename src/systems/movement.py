"""System for handling entity movement towards task targets."""

import tcod.ecs
from src.components import core

class MovementSystem:
    """System responsible for updating entity positions based on active Tasks."""

    def update(self, world: tcod.ecs.World) -> None:
        """Move entities with Position and Task components towards their target.

        Args:
            world: The TCOD ECS world containing entities to update.
        """
        for entity in world.Q.all_of(components=[core.Position, core.Task]):
            pos = entity.components[core.Position]
            task = entity.components[core.Task]
            
            # Check if already within reach of target (Chebyshev distance)
            distance = max(abs(pos.x - task.target_x), abs(pos.y - task.target_y))
            
            if distance <= task.reach:
                if core.Worker in entity.components:
                    # Only set to IDLE if they were MOVING
                    if entity.components[core.Worker].state == core.WorkerState.MOVING:
                        entity.components[core.Worker].state = core.WorkerState.IDLE
                continue

            dx = 0
            if task.target_x > pos.x: dx = 1
            elif task.target_x < pos.x: dx = -1
            
            dy = 0
            if task.target_y > pos.y: dy = 1
            elif task.target_y < pos.y: dy = -1
            
            # Update position
            new_pos = core.Position(x=pos.x + dx, y=pos.y + dy)
            entity.components[core.Position] = new_pos
            
            if core.Worker in entity.components:
                entity.components[core.Worker].state = core.WorkerState.MOVING
