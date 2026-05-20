"""Tests for visual feedback in RenderingSystem."""

import unittest
import tcod
import tcod.ecs
from src.components import core
from src.systems import rendering

class TestRenderingFeedback(unittest.TestCase):
    """Test suite for validating entity rendering changes based on state."""

    def test_building_site_rendering_progress(self):
        """Verify that BuildingSite character/color changes with progress."""
        world = tcod.ecs.World()
        site = world.new_entity()
        site.components[core.Position] = core.Position(x=0, y=0)
        site.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=100)
        site.components[core.Renderable] = core.Renderable(char=".", color=(100, 100, 100))
        
        console = tcod.console.Console(width=10, height=10)
        system = rendering.RenderingSystem()
        
        # 0% progress
        system.update(world, console)
        self.assertEqual(chr(console.ch[0, 0]), ".")
        
        # 50% progress
        site.components[core.BuildingSite] = core.BuildingSite(progress=50, effort=100)
        system.update(world, console)
        # We expect it to be different from "." (e.g., "+")
        self.assertNotEqual(chr(console.ch[0, 0]), ".")
        
        # 100% progress
        site.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
        site.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        system.update(world, console)
        # We expect it to show the finished zone representation (e.g., "H")
        self.assertEqual(chr(console.ch[0, 0]), "H")

    def test_all_zone_type_rendering(self):
        """Verify that all zone types render correctly when complete."""
        world = tcod.ecs.World()
        console = tcod.console.Console(width=10, height=10)
        system = rendering.RenderingSystem()
        
        mapping = {
            core.ZoneType.HITTING_BAY: "H",
            core.ZoneType.PRO_SHOP: "S",
            core.ZoneType.DRIVING_RANGE: "R",
            core.ZoneType.MAINTENANCE: "M"
        }
        
        for zone_type, char in mapping.items():
            world = tcod.ecs.World()
            entity = world.new_entity()
            entity.components[core.Position] = core.Position(x=0, y=0)
            entity.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
            entity.components[core.Zone] = core.Zone(zone_type=zone_type)
            entity.components[core.Renderable] = core.Renderable(char="?", color=(0,0,0))
            
            system.update(world, console)
            self.assertEqual(chr(console.ch[0, 0]), char, f"Failed for {zone_type}")

    def test_default_entity_rendering(self):
        """Verify that normal entities (not sites) render with default color."""
        world = tcod.ecs.World()
        entity = world.new_entity()
        entity.components[core.Position] = core.Position(x=0, y=0)
        entity.components[core.Renderable] = core.Renderable(char="@", color=(123, 123, 123))
        
        console = tcod.console.Console(width=10, height=10)
        system = rendering.RenderingSystem()
        
        system.update(world, console)
        self.assertEqual(list(console.fg[0, 0]), [123, 123, 123])

if __name__ == '__main__':
    unittest.main()
