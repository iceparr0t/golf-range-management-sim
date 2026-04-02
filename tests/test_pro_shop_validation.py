"""Unit tests for Pro Shop validation logic."""

import tcod.ecs
from src.components import core
from src.systems.validation import ProShopValidationSystem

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

def test_pro_shop_operational_with_door():
    """Verify that a Pro Shop is operational when door is part of enclosure."""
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
    
    # 3. Setup Walls at 3 sides and Door at 1 side
    for dx, dy in [(0, 1), (0, -1), (1, 0)]:
        wall = world.new_entity()
        wall.components[core.Position] = core.Position(x=10+dx, y=10+dy)
        wall.components[core.Renderable] = core.Renderable(char="#", color=(255, 255, 255))
    
    door = world.new_entity()
    door.components[core.Position] = core.Position(x=9, y=10) # x-1
    door.components[core.Renderable] = core.Renderable(char="+", color=(150, 75, 0))
    door.tags.add("door")
    
    # 4. Validate
    system.update(world)
    assert "operational" in shop.tags
