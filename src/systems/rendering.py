"""System for rendering ECS entities to a TCOD console."""

import tcod
import tcod.ecs
from typing import Tuple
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
            if core.Turf in entity.components:
                char, color = self._get_turf_render_data(entity.components[core.Turf])
            
            elif core.BuildingSite in entity.components:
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

    def _get_turf_render_data(self, turf: core.Turf) -> Tuple[str, Tuple[int, int, int]]:
        """Determine the visual glyph and color for a turf tile.

        Args:
            turf: The Turf component.

        Returns:
            A tuple of (character, color).
        """
        if turf.turf_type == core.TurfType.MAT:
            return "#", (100, 100, 100) # Gray
        
        # Grass growth stages
        if turf.state == core.TurfState.DIRT:
            return ".", (139, 69, 19) # Brown
        elif turf.state == core.TurfState.SPROUT:
            return ",", (144, 238, 144) # Light Green
        else: # MATURE
            # Fade color based on health
            green = int(50 + (150 * (turf.health / 100)))
            return "\"", (0, green, 0) # Dark Green


class UIRenderingSystem:
    """System responsible for drawing the management UI (Sidebar, Footer)."""

    def update(self, world: tcod.ecs.World, root_console: tcod.console.Console, tick: int) -> None:
        """Draw the UI panels and frames to the root console.

        Args:
            world: The TCOD ECS world.
            root_console: The main TCOD console.
            tick: The current simulation tick count.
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

        manager = list(world.Q.all_of(tags=["manager"]))[0]

        # Display Global Stats in Sidebar
        root_console.print(
            x=constants.VIEWPORT_WIDTH + 1,
            y=2,
            string=f"Tick: {tick}",
            fg=(200, 200, 200)
        )
        
        if core.Treasury in manager.components:
            balance = manager.components[core.Treasury].balance
            root_console.print(
                x=constants.VIEWPORT_WIDTH + 1,
                y=4,
                string=f"Funds: ${balance}",
                fg=(0, 255, 0)
            )

        # Display Build Mode
        # I'll look for both BuildMode and TurfType if they exist
        mode_str = "HITTING_BAY_MAT"
        for comp_type, comp_val in manager.components.items():
            if comp_type.__name__ == "BuildMode":
                mode_str = comp_val.name
                break
        
        turf_type = manager.components.get(core.TurfType, core.TurfType.MAT)
        
        root_console.print(
            x=constants.VIEWPORT_WIDTH + 1,
            y=6,
            string=f"Build: {mode_str}",
            fg=(255, 128, 0)
        )
        root_console.print(
            x=constants.VIEWPORT_WIDTH + 1,
            y=7,
            string=f"Turf: {turf_type.name}",
            fg=(0, 200, 255)
        )
        root_console.print(
            x=constants.VIEWPORT_WIDTH + 1,
            y=8,
            string="(T)urf (C)ounter",
            fg=(150, 150, 150)
        )
        root_console.print(
            x=constants.VIEWPORT_WIDTH + 1,
            y=9,
            string="(H)ire Staff ($100)",
            fg=(200, 200, 0)
        )

        # Display Selection Details
        selected_entities = list(world.Q.all_of(components=[core.Selected, core.Position]))
        if selected_entities:
            entity = selected_entities[0]
            pos = entity.components[core.Position]
            
            y_start = 7
            root_console.print(
                x=constants.VIEWPORT_WIDTH + 1,
                y=y_start,
                string="--- Selection ---",
                fg=(255, 255, 0)
            )
            root_console.print(
                x=constants.VIEWPORT_WIDTH + 1,
                y=y_start + 1,
                string=f"Pos: ({pos.x}, {pos.y})",
                fg=(200, 200, 200)
            )
            
            y_offset = y_start + 3
            # Component-specific details
            if core.Worker in entity.components:
                state = entity.components[core.Worker].state.name
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset, string=f"Type: Staff", fg=(0, 255, 255))
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset+1, string=f"State: {state}", fg=(200, 200, 200))
                y_offset += 3
            
            if core.Golfer in entity.components:
                state = entity.components[core.Golfer].state.name
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset, string=f"Type: Golfer", fg=(255, 255, 255))
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset+1, string=f"State: {state}", fg=(200, 200, 200))
                y_offset += 3

            if core.BuildingSite in entity.components:
                site = entity.components[core.BuildingSite]
                percent = int((site.progress / site.effort) * 100)
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset, string=f"Type: Site", fg=(150, 150, 150))
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset+1, string=f"Build: {percent}%", fg=(200, 200, 200))
                y_offset += 3

            if core.Turf in entity.components:
                turf = entity.components[core.Turf]
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset, string=f"Type: {turf.turf_type.name}", fg=(0, 200, 0))
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset+1, string=f"State: {turf.state.name}", fg=(200, 200, 200))
                if turf.turf_type == core.TurfType.GRASS:
                    root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset+2, string=f"Health: {turf.health}%", fg=(200, 200, 200))
                else:
                    root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset+2, string=f"Wear: {turf.wear}%", fg=(200, 200, 200))
                y_offset += 4

            # Display active tags
            if entity.tags:
                tags_str = ", ".join(list(entity.tags))
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset, string=f"Tags:", fg=(150, 150, 150))
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset+1, string=f"{tags_str}", fg=(200, 200, 200))
                y_offset += 3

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

        manager = list(world.Q.all_of(tags=["manager"]))[0]
        
        # Display Message Log
        if core.MessageLog in manager.components:
            log_comp = manager.components[core.MessageLog]
            max_lines = constants.FOOTER_HEIGHT - 2
            # Get the last max_lines messages
            messages_to_draw = log_comp.messages[-max_lines:]
            
            y_offset = constants.VIEWPORT_HEIGHT + 1
            for msg in messages_to_draw:
                root_console.print(
                    x=1,
                    y=y_offset,
                    string=msg,
                    fg=(200, 200, 200)
                )
                y_offset += 1


class FloatingIndicatorSystem:
    """System responsible for aging and removing floating visual indicators."""

    def update(self, world: tcod.ecs.World) -> None:
        """Process all floating indicators.

        Args:
            world: The TCOD ECS world.
        """
        for entity in world.Q.all_of(components=[core.FloatingIndicator]):
            indicator = entity.components[core.FloatingIndicator]
            indicator.duration -= 1
            if indicator.duration <= 0:
                entity.tags.add("destroyed")
