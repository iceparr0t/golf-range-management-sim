"""Unit tests for TurfSystem lifecycle logic."""

import tcod.ecs
from src.components import core
from src.systems.turf import TurfSystem
from src import constants

def test_grass_no_automatic_growth():
    """Verify that Grass does NOT transition states without worker tasks."""
    world = tcod.ecs.World()
    system = TurfSystem()
    
    tile = world.new_entity()
    tile.components[core.Position] = core.Position(x=10, y=10)
    tile.components[core.Turf] = core.Turf(turf_type=core.TurfType.GRASS, state=core.TurfState.DIRT)
    
    # Tick many times
    for _ in range(100):
        system.update(world)
        
    # Should still be DIRT
    assert tile.components[core.Turf].state == core.TurfState.DIRT

def test_turf_wear_accumulation():
    """Verify that active hitting sessions cause wear on turf."""
    world = tcod.ecs.World()
    system = TurfSystem()
    
    tile = world.new_entity()
    tile.components[core.Position] = core.Position(x=10, y=10)
    tile.components[core.Turf] = core.Turf(turf_type=core.TurfType.GRASS, state=core.TurfState.MATURE, health=100)
    
    golfer = world.new_entity()
    golfer.components[core.Position] = core.Position(x=9, y=10)
    golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING)
    golfer.components[core.UsageTimer] = core.UsageTimer(remaining=10)
    # Link golfer to tile via relation
    golfer.relation_tag[core.UsageTimer] = tile
    
    system.update(world)
    assert tile.components[core.Turf].health == 100 - constants.TURF_WEAR_RATE_GRASS

def test_mat_wear_accumulation():
    """Verify that mats accumulate wear during use."""
    world = tcod.ecs.World()
    system = TurfSystem()
    
    tile = world.new_entity()
    tile.components[core.Position] = core.Position(x=10, y=10)
    tile.components[core.Turf] = core.Turf(turf_type=core.TurfType.MAT, state=core.TurfState.MATURE, wear=0)
    
    golfer = world.new_entity()
    golfer.components[core.Position] = core.Position(x=9, y=10)
    golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING)
    golfer.components[core.UsageTimer] = core.UsageTimer(remaining=10)
    # Link golfer to tile via relation
    golfer.relation_tag[core.UsageTimer] = tile
    
    system.update(world)
    assert tile.components[core.Turf].wear == constants.TURF_WEAR_RATE_MAT

def test_task_spawning_grass_needs_care():
    """Verify that grass spawning seeding/mowing/watering tasks."""
    world = tcod.ecs.World()
    system = TurfSystem()
    
    # Grass at DIRT should spawn Seeding task
    tile = world.new_entity()
    tile.components[core.Position] = core.Position(x=5, y=5)
    tile.components[core.Turf] = core.Turf(turf_type=core.TurfType.GRASS, state=core.TurfState.DIRT)
    
    system.update(world)
    
    # We need to find a way to identify these tasks. 
    # Let's assume they are entities with core.Position, core.BuildingSite (for effort) and a tag.
    tasks = list(world.Q.all_of(components=[core.Position, core.BuildingSite], tags=["task_seeding"]))
    assert len(tasks) == 1
    assert tasks[0].components[core.Position] == core.Position(x=5, y=5)

def test_task_spawning_mat_replacement():
    """Verify that worn mats spawn replacement tasks."""
    world = tcod.ecs.World()
    system = TurfSystem()
    
    tile = world.new_entity()
    tile.components[core.Position] = core.Position(x=5, y=5)
    tile.components[core.Turf] = core.Turf(turf_type=core.TurfType.MAT, state=core.TurfState.MATURE, wear=100)
    
    system.update(world)
    
    tasks = list(world.Q.all_of(components=[core.Position, core.BuildingSite], tags=["task_mat_replacement"]))
    assert len(tasks) == 1
