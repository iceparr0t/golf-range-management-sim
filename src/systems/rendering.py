"""System for rendering ECS entities to a TCOD console."""

import tcod
import tcod.ecs
from src.components import core

class RenderingSystem:
    """System responsible for drawing entities to the screen."""

    def update(self, world: tcod.ecs.World, console: tcod.console.Console) -> None:
        """Render all entities with Position and Renderable components.

        Args:
            world: The TCOD ECS world containing entities to render.
            console: The TCOD console to draw into.
        """
        for entity in world.Q.all_of(components=[core.Position, core.Renderable]):
            pos = entity.components[core.Position]
            rend = entity.components[core.Renderable]
            
            # Bounds check
            if 0 <= pos.x < console.width and 0 <= pos.y < console.height:
                console.print(
                    x=pos.x,
                    y=pos.y,
                    string=rend.char,
                    fg=rend.color
                )
