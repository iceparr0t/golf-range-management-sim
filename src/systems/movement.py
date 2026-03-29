import tcod.ecs
from src.components.core import Position, ActiveTask

def movement_system(world: tcod.ecs.Registry):
    """
    Moves workers toward their active task target.
    """
    for worker in world.Q.all_of(components=[Position, ActiveTask]):
        task_data = worker.components[ActiveTask]
        if not task_data:
            continue
            
        type, target = task_data
        if not target or Position not in target.components:
            continue
            
        # Target position
        tx, ty = target.components[Position]
        # Current position
        cx, cy = worker.components[Position]
        
        # Simple step toward target
        dx = np.sign(tx - cx)
        dy = np.sign(ty - cy)
        
        if dx != 0 or dy != 0:
            worker.components[Position] = (cx + dx, cy + dy)
            worker_name = worker.components.get(("name", str), "Worker")
            print(f"DEBUG: {worker_name} moving to ({cx + dx}, {cy + dy}) toward {target.components.get(('name', str), 'Target')}")

import numpy as np # Needed for np.sign
