"""Tests for the economy system and treasury."""

import unittest
import tcod.ecs
from src.main import init_world
from src.components import core

class TestEconomy(unittest.TestCase):
    """Test suite for validating treasury and financial logic."""

    def test_treasury_initialization(self):
        """Verify that the world manager has a treasury with initial balance."""
        world = init_world()
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        
        self.assertIn(core.Treasury, manager.components)
        # Assuming initial balance is 0 or some starting value
        self.assertGreaterEqual(manager.components[core.Treasury].balance, 0)

    def test_payment_area_identification(self):
        """Verify that pro-shop zones are tagged as payment areas when complete."""
        from src.systems.construction import ConstructionSystem
        world = tcod.ecs.World()
        site = world.new_entity()
        site.components[core.Position] = core.Position(x=10, y=10)
        site.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
        site.components[core.BuildingSite] = core.BuildingSite(progress=99, effort=100)
        
        # Add Counter and Walls
        counter = world.new_entity()
        counter.components[core.Position] = core.Position(x=10, y=10)
        counter.components[core.Counter] = core.Counter()
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            wall = world.new_entity()
            wall.components[core.Position] = core.Position(x=10+dx, y=10+dy)
            wall.components[core.Renderable] = core.Renderable(char="#", color=(0,0,0))

        # Worker to finish it
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=10, y=10)
        worker.components[core.Worker] = core.Worker()
        worker.components[core.Task] = core.Task(target_x=10, target_y=10)
        
        system = ConstructionSystem()
        from src.systems.validation import ProShopValidationSystem
        val_system = ProShopValidationSystem()
        
        system.update(world) # Progress 99 -> 100
        system.update(world) # Completion logic runs -> adds payment_area
        val_system.update(world) # adds operational
        
        pro_shops = list(world.Q.all_of(
            components=[core.Position, core.Zone],
            tags=["payment_area", "operational"]
        ))
        
        self.assertGreater(len(pro_shops), 0, "No payment areas found after completion")

if __name__ == '__main__':
    unittest.main()
