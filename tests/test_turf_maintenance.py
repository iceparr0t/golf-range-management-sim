"""Unit tests for worker interaction with turf maintenance tasks."""

import tcod.ecs
from src.components import core
from src.systems.task_assignment import TaskAssignmentSystem
from src.systems.construction import ConstructionSystem

def test_worker_completes_seeding():
    """Verify that a worker completing a seeding task advances grass state."""
    world = tcod.ecs.World()
    assigner = TaskAssignmentSystem()
    constructor = ConstructionSystem()
    
    # 1. Setup Turf in DIRT
    tile = world.new_entity()
    tile.components[core.Position] = core.Position(x=5, y=5)
    tile.components[core.Turf] = core.Turf(turf_type=core.TurfType.GRASS, state=core.TurfState.DIRT)
    
    # 2. Setup Task
    task = world.new_entity()
    task.components[core.Position] = core.Position(x=5, y=5)
    task.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=10)
    task.tags.add("task_seeding")
    
    # 3. Setup Worker
    worker = world.new_entity()
    worker.components[core.Position] = core.Position(x=4, y=5)
    worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
    worker.components[core.Fatigue] = core.Fatigue(level=0)
    
    # 4. Assign Task
    assigner.update(world)
    assert core.Task in worker.components
    assert worker.components[core.Task].target_x == 5
    
    # 5. Complete Task
    for _ in range(11):
        constructor.update(world)
        
    # Task should be gone
    assert core.Task not in worker.components
    
    # Turf should have advanced to SPROUT (or at least no longer be DIRT)
    # Note: This logic needs to be added to ConstructionSystem or similar.
    assert tile.components[core.Turf].state == core.TurfState.SPROUT

def test_worker_completes_mat_replacement():
    """Verify that replacing a mat resets its wear."""
    world = tcod.ecs.World()
    assigner = TaskAssignmentSystem()
    constructor = ConstructionSystem()
    
    tile = world.new_entity()
    tile.components[core.Position] = core.Position(x=5, y=5)
    tile.components[core.Turf] = core.Turf(turf_type=core.TurfType.MAT, state=core.TurfState.MATURE, wear=100)
    
    task = world.new_entity()
    task.components[core.Position] = core.Position(x=5, y=5)
    task.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=10)
    task.tags.add("task_mat_replacement")
    
    worker = world.new_entity()
    worker.components[core.Position] = core.Position(x=4, y=5)
    worker.components[core.Worker] = core.Worker()
    worker.components[core.Fatigue] = core.Fatigue(level=0)
    
    assigner.update(world)
    for _ in range(11):
        constructor.update(world)
        
    assert tile.components[core.Turf].wear == 0
