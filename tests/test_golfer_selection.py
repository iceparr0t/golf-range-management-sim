"""Unit tests for golfer hitting tile selection based on turf condition."""

import tcod.ecs
from src.components import core
from src.systems.golfer_ai import GolferAISystem
from src.systems.turf import TurfSystem

def test_golfer_chooses_best_turf():
    """Verify that a golfer selects the hitting tile with best health/wear."""
    world = tcod.ecs.World()
    system = GolferAISystem()
    
    # 1. Setup Hitting Bay Zone with 3 tiles
    bay_pos1 = core.Position(x=10, y=10)
    bay_pos2 = core.Position(x=10, y=11)
    bay_pos3 = core.Position(x=10, y=12)
    
    zone_comp = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
    
    # Tile 1: Worn Grass (20 health)
    tile1 = world.new_entity()
    tile1.components[core.Position] = bay_pos1
    tile1.components[core.Zone] = zone_comp
    tile1.components[core.Turf] = core.Turf(turf_type=core.TurfType.GRASS, state=core.TurfState.MATURE, health=20)
    
    # Tile 2: Pristine Grass (100 health)
    tile2 = world.new_entity()
    tile2.components[core.Position] = bay_pos2
    tile2.components[core.Zone] = zone_comp
    tile2.components[core.Turf] = core.Turf(turf_type=core.TurfType.GRASS, state=core.TurfState.MATURE, health=100)
    
    # Tile 3: Sprout (not usable)
    tile3 = world.new_entity()
    tile3.components[core.Position] = bay_pos3
    tile3.components[core.Zone] = zone_comp
    tile3.components[core.Turf] = core.Turf(turf_type=core.TurfType.GRASS, state=core.TurfState.SPROUT, health=100)
    
    # 2. Setup Golfer ready to hit
    golfer = world.new_entity()
    golfer.components[core.Position] = core.Position(x=5, y=5)
    golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.PAYING)
    golfer.tags.add("paid")
    
    # 3. Process Golfer - should pick Tile 2
    system.update(world)
    
    assert core.Task in golfer.components
    task = golfer.components[core.Task]
    # In Phase 3, they move to ADJACENT (target_x - 1)
    # Let's check if they target (9, 11)
    assert task.target_x == 9
    assert task.target_y == 11

def test_golfer_hitting_adjacent():
    """Verify that a golfer stands adjacent to the hitting tile and applies wear."""
    world = tcod.ecs.World()
    golfer_system = GolferAISystem()
    turf_system = TurfSystem()
    
    # 1. Setup Hitting Bay
    tile = world.new_entity()
    tile.components[core.Position] = core.Position(x=10, y=10)
    tile.components[core.Turf] = core.Turf(turf_type=core.TurfType.GRASS, state=core.TurfState.MATURE, health=100)
    tile.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
    
    # 2. Setup Golfer
    golfer = world.new_entity()
    golfer.components[core.Position] = core.Position(x=5, y=5)
    golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.PAYING)
    golfer.tags.add("paid")
    
    # 3. Process to HITTING state
    golfer_system.update(world)
    assert core.Task in golfer.components
    
    # Should move to ADJACENT (distance 1)
    task = golfer.components[core.Task]
    dist = max(abs(task.target_x - 10), abs(task.target_y - 10))
    assert dist == 1
    
    # Move golfer to target position
    golfer.components[core.Position] = core.Position(x=task.target_x, y=task.target_y)
    # Clear task to start session (mimic movement system completion)
    del golfer.components[core.Task]
    
    # 4. Session starts
    from src.systems.golfer_ai import SessionSystem
    session_system = SessionSystem()
    session_system.update(world)
    
    assert core.UsageTimer in golfer.components
    
    # 5. TurfSystem should apply wear to the target, not the golfer's position
    turf_system.update(world)
    
    assert tile.components[core.Turf].health < 100
