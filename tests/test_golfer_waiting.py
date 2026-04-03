"""Unit tests for golfer waiting behavior."""

import unittest
import tcod.ecs
from src.systems.golfer_ai import GolferAISystem, EconomySystem
from src.components import core
from src import constants

def test_golfer_waits_if_no_bays():
    """Verify that a golfer waits at the counter if no bays are available."""
    world = tcod.ecs.World()
    
    manager = world.new_entity()
    manager.tags.add("manager")
    manager.components[core.Treasury] = core.Treasury(balance=0)
    manager.components[core.MessageLog] = core.MessageLog(messages=[])
    
    # 1. Setup Operational Shop with counter
    shop = world.new_entity()
    shop.components[core.Position] = core.Position(x=10, y=10)
    shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
    shop.tags.add("operational")
    shop.tags.add("payment_area")
    
    counter = world.new_entity()
    counter.components[core.Position] = core.Position(x=10, y=10)
    counter.components[core.Counter] = core.Counter()
    
    # 2. Setup Golfer who just paid
    golfer = world.new_entity()
    golfer.components[core.Position] = core.Position(x=10, y=11) # at counter
    golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.PAYING)
    golfer.tags.add("paid")
    
    # 3. No bays exist!
    
    ai_system = GolferAISystem()
    ai_system.update(world)
    
    # Golfer should still be in PAYING state
    assert golfer.components[core.Golfer].state == core.GolferState.PAYING
    # Message should be logged
    assert "Golfer waiting for a hitting bay..." in manager.components[core.MessageLog].messages
