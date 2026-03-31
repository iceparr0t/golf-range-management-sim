import tcod
import tcod.ecs
from src.components.core import Position, Renderable

class RenderingSystem:
    def update(self, world: tcod.ecs.World, console: tcod.console.Console) -> None:
        """Render all entities with Position and Renderable components."""
        for entity in world.Q.all_of(components=[Position, Renderable]):
            pos = entity.components[Position]
            rend = entity.components[Renderable]
            
            # Bounds check
            if 0 <= pos.x < console.width and 0 <= pos.y < console.height:
                console.print(
                    x=pos.x,
                    y=pos.y,
                    string=rend.char,
                    fg=rend.color
                )
