import tcod.ecs
from src.components.core import BuildingProgress, Identity, IdentityComponent, ActiveTask, Position, Area

def construction_system(world: tcod.ecs.Registry):
    """
    Iterates through entities (Workers) with a BUILD task and progresses construction on the target.
    """
    for worker in world.Q.all_of(components=[ActiveTask]):
        task_data = worker.components[ActiveTask]
        if not task_data or task_data[0] != "BUILD":
            continue
            
        type, target = task_data
        
        if target and BuildingProgress in target.components:
            # Determine proximity to the target
            cx, cy = worker.components[Position]
            
            is_near = False
            if Area in target.components:
                # Check if worker is adjacent to ANY tile in the area
                for tx, ty in target.components[Area]:
                    if abs(tx - cx) <= 1 and abs(ty - cy) <= 1:
                        is_near = True
                        break
            elif Position in target.components:
                tx, ty = target.components[Position]
                if abs(tx - cx) <= 1 and abs(ty - cy) <= 1:
                    is_near = True
            
            if is_near:
                current, goal = target.components[BuildingProgress]
                if current < goal:
                    # Progress construction
                    target.components[BuildingProgress] = (current + 1, goal)
                    worker_name = worker.components.get(("name", str), "Unknown Worker")
                    target_name = target.components.get(("name", str), "Building Site")
                    print(f"Worker {worker_name} is building {target_name}... ({current+1}/{goal})")
                    
                    if current + 1 >= goal:
                        # Construction complete!
                        print(f"Construction of {target_name} is complete!")
                        target.components[IdentityComponent] = Identity.BUILDING
                        # Remove the task from the worker
                        worker.components[ActiveTask] = None
            else:
                # Too far away! Handled by movement system
                pass
