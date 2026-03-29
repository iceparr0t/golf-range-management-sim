import tcod.ecs
from src.components.core import ActiveTask, TaskDefinition, Identity, IdentityComponent, UNASSIGNED, Name

def task_assignment_system(world: tcod.ecs.Registry):
    """
    Finds idle workers and assigns them to unassigned tasks.
    """
    # 1. Find all unassigned tasks
    available_tasks = list(world.Q.all_of(tags=[UNASSIGNED], components=[TaskDefinition]))
    
    if not available_tasks:
        return

    # 2. Find all idle workers (STAFF with no ActiveTask or ActiveTask=None)
    idle_workers = []
    for worker in world.Q.all_of(components=[IdentityComponent]):
        if worker.components[IdentityComponent] == Identity.STAFF:
            if ActiveTask not in worker.components or worker.components[ActiveTask] is None:
                idle_workers.append(worker)

    # 3. Assign tasks to workers
    for worker in idle_workers:
        if not available_tasks:
            break
            
        task_entity = available_tasks.pop(0)
        
        # Claim the task
        task_type, _ = task_entity.components[TaskDefinition]
        worker.components[ActiveTask] = (task_type, task_entity)
        task_entity.tags.remove(UNASSIGNED)
        
        worker_name = worker.components.get(Name, "Unknown Worker")
        task_name = task_entity.components.get(Name, "Unknown Task")
        print(f"DEBUG: Assigned {worker_name} to task: {task_name} ({task_type})")
