"""System for rendering ECS entities to a TCOD console."""

import tcod
import tcod.ecs
from src.components import core
from src import constants


class RenderingSystem:
    """System responsible for drawing entities to the screen."""

    def update(self, world: tcod.ecs.World, console: tcod.console.Console) -> None:
        """Render all entities with Position and Renderable components.

        Args:
            world: The TCOD ECS world containing entities to render.
            console: The TCOD console to draw into (typically the viewport).
        """
        # Get all renderable entities
        entities = list(world.Q.all_of(components=[core.Position, core.Renderable]))
        
        # Sort by z_index so higher values are drawn last (on top)
        entities.sort(key=lambda e: e.components[core.Renderable].z_index)

        for entity in entities:
            pos = entity.components[core.Position]
            rend = entity.components[core.Renderable]
            
            # Default values from the Renderable component
            char = rend.char
            color = rend.color

            # Special logic for building sites and zones
            if core.BuildingSite in entity.components:
                site = entity.components[core.BuildingSite]
                if site.is_complete:
                    # Show zone type character
                    if core.Zone in entity.components:
                        zone_type = entity.components[core.Zone].zone_type
                        if zone_type == core.ZoneType.HITTING_BAY:
                            char = "H"
                            color = (0, 200, 0) # Green
                        elif zone_type == core.ZoneType.PRO_SHOP:
                            char = "S"
                            color = (200, 0, 200) # Magenta
                        elif zone_type == core.ZoneType.DRIVING_RANGE:
                            char = "D"
                            color = (0, 150, 0) # Dark Green
                        elif zone_type == core.ZoneType.MAINTENANCE:
                            char = "M"
                            color = (150, 150, 150) # Gray
                else:
                    # Show progress indicator
                    percent = site.progress / site.effort
                    if percent < 0.33:
                        char = "."
                    elif percent < 0.66:
                        char = "+"
                    else:
                        char = "*"
                    
                    # Fade color from gray to bright
                    intensity = int(100 + (155 * percent))
                    color = (intensity, intensity, intensity)

            # Bounds check and print
            if 0 <= pos.x < console.width and 0 <= pos.y < console.height:
                console.print(
                    x=pos.x,
                    y=pos.y,
                    string=char,
                    fg=color
                )


class UIRenderingSystem:
    """System responsible for drawing the management UI (Sidebar, Footer)."""

    def update(self, world: tcod.ecs.World, root_console: tcod.console.Console) -> None:
        """Draw the UI panels and frames to the root console.

        Args:
            world: The TCOD ECS world.
            root_console: The main TCOD console.
        """
        # Draw Sidebar border
        root_console.draw_frame(
            x=constants.VIEWPORT_WIDTH,
            y=0,
            width=constants.SIDEBAR_WIDTH,
            height=constants.SCREEN_HEIGHT,
            title="Stats",
            fg=(255, 255, 255),
            bg=(0, 0, 0),
        )

        # Draw Footer border
        root_console.draw_frame(
            x=0,
            y=constants.VIEWPORT_HEIGHT,
            width=constants.VIEWPORT_WIDTH,
            height=constants.FOOTER_HEIGHT,
            title="Messages",
            fg=(255, 255, 255),
            bg=(0, 0, 0),
        )
