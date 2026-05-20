"""Unit tests for Pro Shop validation logic."""

import tcod.ecs
from src.components import core
from src.systems.validation import ProShopValidationSystem
from src.systems.construction import ConstructionSystem

def test_pro_shop_operational_with_counter_and_walls():
    """Verify that a Pro Shop is operational when counter and walls exist."""
    world = tcod.ecs.World()
    system = ProShopValidationSystem()
    
    # 1. Setup Pro Shop Zone at (10, 10)
    shop = world.new_entity()
    shop.components[core.Position] = core.Position(x=10, y=10)
    shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
    
    # 2. Setup Counter at (10, 10)
    counter = world.new_entity()
    counter.components[core.Position] = core.Position(x=10, y=10)
    counter.components[core.Counter] = core.Counter()
    
    # 3. Setup Walls at cardinal directions
    for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
        wall = world.new_entity()
        wall.components[core.Position] = core.Position(x=10+dx, y=10+dy)
        wall.components[core.Renderable] = core.Renderable(char="#", color=(255, 255, 255))
    
    # 4. Validate
    system.update(world)
    assert "operational" in shop.tags

def test_pro_shop_not_operational_without_walls():
    """Verify that a Pro Shop is NOT operational when missing walls."""
    world = tcod.ecs.World()
    system = ProShopValidationSystem()
    
    shop = world.new_entity()
    shop.components[core.Position] = core.Position(x=10, y=10)
    shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
    
    counter = world.new_entity()
    counter.components[core.Position] = core.Position(x=10, y=10)
    counter.components[core.Counter] = core.Counter()
    
    system.update(world)
    assert "operational" not in shop.tags

def test_counter_completion_affects_validation():
    """Verify shop only operational after counter construction is finished."""
    world = tcod.ecs.World()
    val_system = ProShopValidationSystem()
    con_system = ConstructionSystem()
    
    # 1. Setup Enclosed Shop with Unfinished Counter
    shop = world.new_entity()
    shop.components[core.Position] = core.Position(x=10, y=10)
    shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
    shop.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
    
    counter = world.new_entity()
    counter.components[core.Position] = core.Position(x=10, y=10)
    counter.components[core.Counter] = core.Counter()
    counter.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=10)
    # Use frozen dataclass init
    counter.components[core.Renderable] = core.Renderable(char="c", color=(0,0,0), z_index=5)
    
    for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
        wall = world.new_entity()
        wall.components[core.Position] = core.Position(x=10+dx, y=10+dy)
        wall.components[core.Renderable] = core.Renderable(char="#", color=(0,0,0))
        
    # 2. Validate (should NOT be operational)
    val_system.update(world)
    assert "operational" not in shop.tags
    
    # 3. Finish Counter
    worker = world.new_entity()
    worker.components[core.Position] = core.Position(x=10, y=11)
    worker.components[core.Worker] = core.Worker()
    worker.components[core.Fatigue] = core.Fatigue(level=0)
    # Task needs reach=1 to work from adjacent tile
    worker.components[core.Task] = core.Task(target_x=10, target_y=10, reach=1)
    
    for _ in range(11):
        con_system.update(world)
    
    # Check progress
    assert counter.components[core.BuildingSite].progress >= 10
    
    # 4. Finalize & Re-Validate
    val_system.update(world)
    assert counter.components[core.Renderable].char == "C"
    assert "operational" in shop.tags

def test_pro_shop_multi_tile_validation():
    """Verify that a multi-tile shop is operational if any tile has a counter."""
    world = tcod.ecs.World()
    system = ProShopValidationSystem()
    
    # 1. Setup Pro Shop Zone (2 tiles: (10,10) and (11,10))
    shop1 = world.new_entity()
    shop1.components[core.Position] = core.Position(x=10, y=10)
    shop1.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
    shop1.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
    
    shop2 = world.new_entity()
    shop2.components[core.Position] = core.Position(x=11, y=10)
    shop2.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
    shop2.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
    
    # 2. Add Counter to tile 1
    counter = world.new_entity()
    counter.components[core.Position] = core.Position(x=10, y=10)
    counter.components[core.Counter] = core.Counter()
    counter.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
    
    # 3. Add walls around both
    # Shop 1 needs (9,10), (10,9), (10,11). (11,10) is other shop tile.
    # Shop 2 needs (12,10), (11,9), (11,11). (10,10) is other shop tile.
    for wx, wy in [(9,10), (10,9), (10,11), (11,9), (11,11), (12,10)]:
        wall = world.new_entity()
        wall.components[core.Position] = core.Position(x=wx, y=wy)
        wall.components[core.Renderable] = core.Renderable(char="#", color=(0,0,0))
        
    # 4. Validate
    system.update(world)
    assert "operational" in shop1.tags
    assert "operational" in shop2.tags
