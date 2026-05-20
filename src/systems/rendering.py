"""System for rendering ECS entities to a TCOD console."""

import tcod
import tcod.ecs
from typing import Tuple
from src.components import core
from src.systems.placeables import PlaceableSystem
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
        # Find the left edge of all driving range zones for distance markers
        driving_range_min_x = None
        for entity in world.Q.all_of(components=[core.Position, core.Zone]):
            if entity.components[core.Zone].zone_type == core.ZoneType.DRIVING_RANGE:
                x = entity.components[core.Position].x
                if driving_range_min_x is None or x < driving_range_min_x:
                    driving_range_min_x = x

        for entity in entities:
            pos = entity.components[core.Position]
            rend = entity.components[core.Renderable]
            
            # Default values from the Renderable component
            char = rend.char
            color = rend.color

            # Special logic for building sites and zones
            if core.Turf in entity.components:
                char, color = self._get_turf_render_data(entity.components[core.Turf])
            
            elif core.Placeable in entity.components:
                placeable = entity.components[core.Placeable]
                char = PlaceableSystem.get_render_char(placeable.placeable_type)
                color = {
                    core.PlaceableType.BALL_DISPENSER: (0, 200, 200),
                    core.PlaceableType.BALL_WASHER: (150, 150, 255),
                    core.PlaceableType.BENCH: (139, 90, 43),
                }.get(placeable.placeable_type, (200, 200, 200))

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
                            if driving_range_min_x is not None:
                                distance = pos.x - driving_range_min_x
                                char = str(distance % 10)
                            else:
                                char = "R"
                            color = (0, 220, 0)  # Bright Green
                        elif zone_type == core.ZoneType.BREAKROOM:
                            char = "B"
                            color = (200, 180, 100) # Beige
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
            if balance < 0:
                balance_color = (255, 50, 50)
            elif balance < 100:
                balance_color = (255, 200, 0)
            else:
                balance_color = (0, 255, 0)
            root_console.print(
                x=constants.VIEWPORT_WIDTH + 1,
                y=4,
                string=f"Funds: ${balance}",
                fg=balance_color
            )

        # Display Build Mode
        build_mode = manager.components.get(core.BuildMode, core.BuildMode.HITTING_BAY_MAT)
        mode_str = build_mode.name
        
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
        if build_mode == core.BuildMode.PLACEABLE:
            pt = manager.components.get(core.PlaceableType, core.PlaceableType.BALL_DISPENSER)
            root_console.print(
                x=constants.VIEWPORT_WIDTH + 1,
                y=8,
                string=f"Place: {pt.name}",
                fg=(0, 200, 200)
            )
        else:
            root_console.print(
                x=constants.VIEWPORT_WIDTH + 1,
                y=8,
                string="(T)urf (C)ounter (R)ange",
                fg=(150, 150, 150)
            )
        root_console.print(
            x=constants.VIEWPORT_WIDTH + 1,
            y=9,
            string=f"(H)ire Staff (${constants.WORKER_HIRING_COST})",
            fg=(200, 200, 0)
        )

        # Pricing controls
        if core.Treasury in manager.components:
            treasury = manager.components[core.Treasury]
            root_console.print(
                x=constants.VIEWPORT_WIDTH + 1,
                y=10,
                string=f"Bucket: ${treasury.bucket_price} (+/-)",
                fg=(200, 200, 200)
            )
            root_console.print(
                x=constants.VIEWPORT_WIDTH + 1,
                y=11,
                string=f"Premium: ${treasury.premium_price} ([/])",
                fg=(200, 200, 200)
            )

        worker_count = len(list(world.Q.all_of(components=[core.Worker])))
        root_console.print(
            x=constants.VIEWPORT_WIDTH + 1,
            y=12,
            string=f"Staff: {worker_count} (${worker_count * constants.WORKER_DAILY_WAGE}/cycle)",
            fg=(200, 200, 200)
        )

        # Satisfaction rating
        if core.SatisfactionTracker in manager.components:
            tracker = manager.components[core.SatisfactionTracker]
            if tracker.total_golfers > 0:
                avg = tracker.total_rating / tracker.total_golfers
                if avg >= 60:
                    stars = int(avg / 20)
                    rating_str = "★" * min(stars, 5) + "☆" * (5 - min(stars, 5))
                elif avg >= 30:
                    rating_str = "★★★☆☆"
                else:
                    rating_str = "★★☆☆☆"
                root_console.print(
                    x=constants.VIEWPORT_WIDTH + 1,
                    y=13,
                    string=f"Rating: {rating_str}",
                    fg=(255, 215, 0)
                )
            else:
                root_console.print(
                    x=constants.VIEWPORT_WIDTH + 1,
                    y=13,
                    string="Rating: N/A",
                    fg=(150, 150, 150)
                )
        
        # Pause/Speed display
        if core.SimulationState in manager.components:
            sim = manager.components[core.SimulationState]
            if sim.paused:
                root_console.print(
                    x=constants.VIEWPORT_WIDTH + 1,
                    y=14,
                    string="** PAUSED **",
                    fg=(255, 255, 0)
                )
            else:
                root_console.print(
                    x=constants.VIEWPORT_WIDTH + 1,
                    y=14,
                    string=f"Speed: {sim.speed:.1f}x",
                    fg=(150, 150, 150)
                )



        # Display Selection Details
        selected_entities = list(world.Q.all_of(components=[core.Selected, core.Position]))
        if selected_entities:
            entity = selected_entities[0]
            pos = entity.components[core.Position]
            
            y_start = 15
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
                if core.Fatigue in entity.components:
                    fatigue = entity.components[core.Fatigue]
                    root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset+2, string=f"Fatigue: {int(fatigue.level)}/{constants.FATIGUE_MAX}", fg=(200, 200, 200))
                if core.WorkerSkill in entity.components:
                    skill = entity.components[core.WorkerSkill]
                    xp_progress = int((skill.experience / constants.XP_PER_LEVEL) * 100) if constants.XP_PER_LEVEL > 0 else 0
                    root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset+3, string=f"Skill: Lv.{skill.level} ({xp_progress}%)", fg=(0, 255, 100))
                y_offset += 4
            if core.Golfer in entity.components:
                g = entity.components[core.Golfer]
                state = g.state.name
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset, string=f"Type: Golfer", fg=(255, 255, 255))
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset+1, string=f"State: {state}", fg=(200, 200, 200))
                # Skill display
                skill_color = {
                    core.GolferSkill.BEGINNER: (200, 200, 200),
                    core.GolferSkill.INTERMEDIATE: (255, 255, 0),
                    core.GolferSkill.PRO: (255, 215, 0),
                }.get(g.skill, (200, 200, 200))
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset+2, string=f"Skill: {g.skill.name}", fg=skill_color)
                if core.Fatigue in entity.components:
                    fatigue = entity.components[core.Fatigue]
                    root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset+3, string=f"Fatigue: {int(fatigue.level)}/{constants.FATIGUE_MAX}", fg=(200, 200, 200))
                if core.GolferNeeds in entity.components:
                    needs = entity.components[core.GolferNeeds]
                    y_offset += 1
                    root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset, string=f"Thirst: {int(needs.thirst)}%", fg=(100, 150, 255))
                    y_offset += 1
                y_offset += 5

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

            if core.BallPile in entity.components:
                pile = entity.components[core.BallPile]
                max_cap = pile.max_capacity if pile.max_capacity > 0 else constants.BALL_PILE_MAX
                root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset, string=f"Balls: {pile.count}/{max_cap}", fg=(200, 200, 100))
                y_offset += 1

            if core.Placeable in entity.components:
                placeable = entity.components[core.Placeable]
                if placeable.placeable_type == core.PlaceableType.BALL_DISPENSER:
                    root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset, string=f"Dispenser: {placeable.ball_count}/{placeable.max_balls}", fg=(0, 200, 200))
                    y_offset += 1
                elif placeable.placeable_type == core.PlaceableType.BALL_WASHER:
                    root_console.print(x=constants.VIEWPORT_WIDTH + 1, y=y_offset, string=f"Washer: {int(placeable.condition)}%", fg=(150, 150, 255))
                    y_offset += 1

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

        # Game over overlay
        if core.GameOver in manager.components:
            go = manager.components[core.GameOver]

            box_w = 30
            box_h = 9
            box_x = (constants.SCREEN_WIDTH - box_w) // 2
            box_y = (constants.SCREEN_HEIGHT - box_h) // 2

            # Draw filled box background
            for dy in range(box_h):
                for dx in range(box_w):
                    root_console.rgb["bg"][box_y + dy, box_x + dx] = (30, 30, 30)
                    root_console.rgb["fg"][box_y + dy, box_x + dx] = (200, 200, 200)

            # Draw border
            root_console.draw_frame(box_x, box_y, box_w, box_h, fg=(200, 50, 50), bg=(30, 30, 30))

            # Draw text
            cx = box_x + 2
            root_console.print(cx, box_y + 1, "GAME OVER", fg=(255, 50, 50))
            root_console.print(cx, box_y + 2, f"Ticks: {go.tick}", fg=(200, 200, 200))
            root_console.print(cx, box_y + 3, f"Golfers Served: {go.golfers_served}", fg=(200, 200, 200))
            root_console.print(cx, box_y + 4, f"Final Balance: ${go.final_balance}", fg=(255, 100, 100))
            root_console.print(cx, box_y + 5, f"Avg Satisfaction: {go.avg_satisfaction:.1f}", fg=(200, 200, 200))
            root_console.print(cx, box_y + 7, "R - Restart   Esc - Quit", fg=(150, 150, 150))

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
