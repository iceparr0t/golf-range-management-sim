import tcod.ecs
from src.components.core import Position, Task, Worker, WorkerState

class MovementSystem:
    def update(self, world: tcod.ecs.World) -> None:
        """Move entities with Position and Task components towards their target."""
        for entity in world.Q.all_of(components=[Position, Task]):
            pos = entity.components[Position]
            task = entity.components[Task]
            
            dx = 0
            if task.target_x > pos.x: dx = 1
            elif task.target_x < pos.x: dx = -1
            
            dy = 0
            if task.target_y > pos.y: dy = 1
            elif task.target_y < pos.y: dy = -1
            
            # Update position
            new_pos = Position(x=pos.x + dx, y=pos.y + dy)
            entity.components[Position] = new_pos
            
            # Check if reached target
            if new_pos.x == task.target_x and new_pos.y == task.target_y:
                if Worker in entity.components:
                    entity.components[Worker].state = WorkerState.IDLE
                del entity.components[Task]
            else:
                if Worker in entity.components:
                    entity.components[Worker].state = WorkerState.MOVING
                
