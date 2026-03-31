import unittest
import tcod
import tcod.ecs
from src.components.core import Position, Renderable
from src.systems.rendering import RenderingSystem

class TestRenderingSystem(unittest.TestCase):
    def test_render_entities(self):
        """Verify that entities are rendered to the console."""
        world = tcod.ecs.World()
        # Create an entity with Position and Renderable
        player = world.new_entity()
        player.components[Position] = Position(x=5, y=5)
        player.components[Renderable] = Renderable(char="@", color=(255, 0, 0))
        
        # Create a console
        console = tcod.console.Console(width=10, height=10)
        
        # Run rendering system
        system = RenderingSystem()
        system.update(world, console)
        
        # Check if the character was printed (index is y, x)
        # TCOD consoles use (char, fg, bg) for each cell
        self.assertEqual(chr(console.ch[5, 5]), "@")
        # FG color is stored as (R, G, B, A) in newer TCOD? 
        # Actually console.fg is [y, x, RGB]
        self.assertEqual(list(console.fg[5, 5]), [255, 0, 0])

if __name__ == '__main__':
    unittest.main()
