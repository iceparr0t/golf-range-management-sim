"""Unit tests for TurfSystem lifecycle logic."""

import tcod.ecs
from src.components import core
from src.systems.turf import TurfSystem

def test_grass_growth_cycle():
    """Verify that Grass transitions through growth states."""
    world = tcod.ecs.World()
    system = TurfSystem()
    
    # Create a dirt grass tile
    tile = world.new_entity()
    tile.components[core.Position] = core.Position(x=10, y=10)
    tile.components[core.Turf] = core.Turf(turf_type=core.TurfType.GRASS, state=core.TurfState.DIRT)
    
    # Tick the system (should advance growth after N ticks - let's say 10 for now)
    for _ in range(11):
        system.update(world)
    
    assert tile.components[core.Turf].state == core.TurfState.SPROUT
    
    for _ in range(11):
        system.update(world)
        
    assert tile.components[core.Turf].state == core.TurfState.MATURE

def test_turf_wear_accumulation():
    """Verify that active hitting sessions cause wear on turf."""
    world = tcod.ecs.World()
    system = TurfSystem()
    
    tile = world.new_entity()
    tile.components[core.Position] = core.Position(x=10, y=10)
    tile.components[core.Turf] = core.Turf(turf_type=core.TurfType.GRASS, state=core.TurfState.MATURE, health=100)
    
    golfer = world.new_entity()
    golfer.components[core.Position] = core.Position(x=10, y=10) # Stands on it for now
    golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING)
    golfer.components[core.UsageTimer] = core.UsageTimer(remaining=10)
    
    system.update(world)
    
    assert tile.components[core.Turf].health < 100

def test_mat_wear_accumulation():
    """Verify that mats accumulate wear during use."""
    world = tcod.ecs.World()
    system = TurfSystem()
    
    tile = world.new_entity()
    tile.components[core.Position] = core.Position(x=10, y=10)
    tile.components[core.Turf] = core.Turf(turf_type=core.TurfType.MAT, state=core.TurfState.MATURE, wear=0)
    
    golfer = world.new_entity()
    golfer.components[core.Position] = core.Position(x=10, y=10)
    golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING)
    golfer.components[core.UsageTimer] = core.UsageTimer(remaining=10)
    
    system.update(world)
    
    assert tile.components[core.Turf].wear > 0
