"""Unit tests for CounterDuty assignment logic."""

import tcod.ecs
from src.components import core
from src.systems.task_assignment import TaskAssignmentSystem
from src.systems.construction import ConstructionSystem

def test_worker_assigned_to_counter():
    """Verify that an idle worker is assigned to an operational counter."""
    world = tcod.ecs.World()
    system = TaskAssignmentSystem()
    
    # 1. Setup Operational Counter
    # (Needs shop tile at same pos with 'operational' tag)
    shop = world.new_entity()
    shop.components[core.Position] = core.Position(x=10, y=10)
    shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
    shop.tags.add("operational")
    
    counter = world.new_entity()
    counter.components[core.Position] = core.Position(x=10, y=10)
    counter.components[core.Counter] = core.Counter()
    
    # 2. Setup Idle Worker
    worker = world.new_entity()
    worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
    worker.components[core.Fatigue] = core.Fatigue(level=0)
    worker.components[core.Position] = core.Position(x=5, y=5)
    
    # 3. Assign
    system.update(world)
    
    assert core.Task in worker.components
    assert worker.components[core.Task].target_x == 10
    assert worker.components[core.Task].target_y == 9 # y-1
    assert core.CounterDuty in worker.components
    assert "assigned" in counter.tags

def test_counter_becomes_staffed():
    """Verify that a counter is tagged 'staffed' when a worker is present on CounterDuty."""
    world = tcod.ecs.World()
    system = ConstructionSystem()
    
    counter = world.new_entity()
    counter.components[core.Position] = core.Position(x=10, y=10)
    counter.components[core.Counter] = core.Counter()
    
    worker = world.new_entity()
    worker.components[core.Position] = core.Position(x=10, y=9) # behind counter
    worker.components[core.Worker] = core.Worker()
    worker.components[core.Fatigue] = core.Fatigue(level=0)
    worker.components[core.CounterDuty] = core.CounterDuty()
    worker.components[core.Task] = core.Task(target_x=10, target_y=9, reach=0)
    
    system.update(world)
    assert "staffed" in counter.tags
    assert worker.components[core.Worker].state == core.WorkerState.BUSY

def test_worker_reassigned_from_counter_to_building():
    """Verify that a worker leaves the counter to do a building task."""
    world = tcod.ecs.World()
    system = TaskAssignmentSystem()
    
    # 1. Setup Staffed Counter
    counter = world.new_entity()
    counter.components[core.Position] = core.Position(x=10, y=10)
    counter.components[core.Counter] = core.Counter()
    counter.tags.add("assigned")
    counter.tags.add("staffed")
    
    worker = world.new_entity()
    worker.components[core.Position] = core.Position(x=10, y=9)
    worker.components[core.Worker] = core.Worker()
    worker.components[core.Fatigue] = core.Fatigue(level=0)
    worker.components[core.CounterDuty] = core.CounterDuty()
    worker.components[core.Task] = core.Task(target_x=10, target_y=9, reach=0)
    
    # 2. Setup New Building Task
    site = world.new_entity()
    site.components[core.Position] = core.Position(x=20, y=20)
    site.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=10)
    
    # 3. Update assignment
    system.update(world)
    
    # Worker should now be moving to (20, 20)
    assert core.CounterDuty not in worker.components
    assert worker.components[core.Task].target_x == 20
    # Counter should be unassigned/unstaffed
    assert "assigned" not in counter.tags
    assert "staffed" not in counter.tags
