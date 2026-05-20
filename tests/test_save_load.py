"""Tests for save/load system."""

import os
import unittest
import tcod.ecs
from src.components import core
from src.systems.save_load import save_world, load_world
from src import constants


class TestSaveLoad(unittest.TestCase):
    """Test suite for validating world state serialization."""

    def setUp(self):
        self.save_dir = "saves"
        self.save_path = os.path.join(self.save_dir, "test_save.dat")
        os.makedirs(self.save_dir, exist_ok=True)

    def tearDown(self):
        if os.path.exists(self.save_path):
            os.remove(self.save_path)

    def test_save_and_load_preserves_treasury(self):
        """Verify that treasury balance survives a save/load cycle."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=750)

        save_world(world, self.save_path)
        loaded = load_world(self.save_path)

        loaded_manager = list(loaded.Q.all_of(tags=["manager"]))[0]
        self.assertEqual(loaded_manager.components[core.Treasury].balance, 750)

    def test_save_and_load_preserves_worker(self):
        """Verify that worker entities survive a save/load cycle."""
        world = tcod.ecs.World()
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=15, y=20)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.BUSY)
        worker.components[core.Fatigue] = core.Fatigue(level=0)

        save_world(world, self.save_path)
        loaded = load_world(self.save_path)

        workers = list(loaded.Q.all_of(components=[core.Worker]))
        self.assertEqual(len(workers), 1)
        self.assertEqual(workers[0].components[core.Worker].state, core.WorkerState.BUSY)

    def test_save_and_load_preserves_zone(self):
        """Verify that zone entities survive a save/load cycle."""
        world = tcod.ecs.World()
        zone = world.new_entity()
        zone.components[core.Position] = core.Position(x=5, y=5)
        zone.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        zone.tags.add("operational")

        save_world(world, self.save_path)
        loaded = load_world(self.save_path)

        zones = list(loaded.Q.all_of(components=[core.Zone], tags=["operational"]))
        self.assertEqual(len(zones), 1)
        self.assertEqual(zones[0].components[core.Zone].zone_type, core.ZoneType.HITTING_BAY)

    def test_load_nonexistent_file_returns_empty_world(self):
        """Verify that loading a nonexistent file returns an empty world."""
        loaded = load_world("saves/nonexistent_save.dat")
        self.assertIsInstance(loaded, tcod.ecs.World)

    def test_save_creates_file(self):
        """Verify that save actually creates a file."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")

        save_world(world, self.save_path)
        self.assertTrue(os.path.exists(self.save_path))


if __name__ == '__main__':
    unittest.main()
