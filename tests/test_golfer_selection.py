"""Unit tests for golfer hitting tile selection based on turf condition."""

import tcod.ecs
from src.components import core
from src.systems.golfer_ai import GolferAISystem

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
    # In Phase 3, they move to ADJACENT, but for now let's just check the target selection
    # if it's still moving ONTO it. Actually, task.target_x/y is where they MOVE to.
    # The specification says they choose the tile. 
    # Let's check if they target (10, 11)
    assert task.target_x == 10
    assert task.target_y == 11
