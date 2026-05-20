"""Main entry point for the Golf Range Management Sim."""

from enum import Enum, auto
from typing import Optional, List, Tuple
import os
import argparse
import tcod
import tcod.ecs
import tcod.event
from src.components import core
from src.systems import rendering
from src.systems import movement
from src.systems import construction
from src.systems import task_assignment
from src.systems import golfer_ai
from src.systems import logging
from src.systems import satisfaction
from src.systems import golfer_needs
from src.systems import turf
from src.systems import validation
from src.systems import placeables
from src.systems import wages
from src.systems import save_load
from src.systems import fatigue
from src.systems import ball_collection
from src import constants

def init_world() -> tcod.ecs.World:
    """Initialize the ECS world and populate it with starting entities.

    Returns:
        The initialized TCOD ECS world.
    """
    world = tcod.ecs.World()
    
    # Create a global manager entity
    manager = world.new_entity()
    manager.tags.add("manager")
    manager.components[core.Treasury] = core.Treasury(balance=constants.INITIAL_TREASURY_BALANCE)
    manager.components[core.MessageLog] = core.MessageLog(messages=["Simulation Initialized."])
    manager.components[core.SatisfactionTracker] = core.SatisfactionTracker()
    
    # Create a starting worker
    worker = world.new_entity()
    worker.components[core.Position] = core.Position(x=10, y=10)
    worker.components[core.Renderable] = core.Renderable(
        char="W", color=(0, 255, 255), z_index=10
    )
    worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
    worker.components[core.Fatigue] = core.Fatigue(level=0)
    
    # Create the player cursor
    cursor = world.new_entity()
    cursor.components[core.Position] = core.Position(x=40, y=25)
    cursor.components[core.Renderable] = core.Renderable(
        char="X", color=(255, 255, 0), z_index=20
    )
    cursor.tags.add("cursor")
    
    # Create a pre-built Pro-Shop for testing (Enclosed 3x4 area with door and worker space)
    # Walls at 44 and 46
    for wx in [44, 46]:
        for wy in range(23, 27):
            wall = world.new_entity()
            wall.components[core.Position] = core.Position(x=wx, y=wy)
            wall.components[core.Renderable] = core.Renderable(char="#", color=(255, 255, 255))
    # Wall at 23 (Top)
    wall = world.new_entity()
    wall.components[core.Position] = core.Position(x=45, y=23)
    wall.components[core.Renderable] = core.Renderable(char="#", color=(255, 255, 255))
    # Door at 26 (Bottom)
    door = world.new_entity()
    door.components[core.Position] = core.Position(x=45, y=26)
    door.components[core.Renderable] = core.Renderable(char="+", color=(150, 75, 0))
    door.tags.add("door")

    # Pro-Shop Zone (Tiles 24, 25)
    for wy in [24, 25]:
        shop = world.new_entity()
        shop.components[core.Position] = core.Position(x=45, y=wy)
        shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
        shop.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
        shop.tags.add("payment_area")

    # Create a pre-built Counter at (45, 25)
    # Worker will stand at (45, 24)
    counter = world.new_entity()
    counter.components[core.Position] = core.Position(x=45, y=25)
    counter.components[core.Counter] = core.Counter()
    counter.components[core.Renderable] = core.Renderable(
        char="C", color=(200, 200, 0), z_index=5
    )
    
    # Create a pre-built Hitting Bay for testing
    hitting_bay = world.new_entity()
    hitting_bay.components[core.Position] = core.Position(x=50, y=25)
    hitting_bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
    hitting_bay.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
    hitting_bay.components[core.BallPile] = core.BallPile()
    
    return world

def handle_cursor_movement(
    current_pos: core.Position, event: tcod.event.KeyDown
) -> core.Position:
    """Calculate new cursor position based on input.

    Args:
        current_pos: The current position of the cursor.
        event: The key down event.

    Returns:
        The new Position for the cursor.
    """
    dx, dy = 0, 0
    if event.sym == tcod.event.KeySym.UP:
        dy = -1
    elif event.sym == tcod.event.KeySym.DOWN:
        dy = 1
    elif event.sym == tcod.event.KeySym.LEFT:
        dx = -1
    elif event.sym == tcod.event.KeySym.RIGHT:
        dx = 1
    
    # Clamp to viewport bounds
    new_x = max(0, min(constants.VIEWPORT_WIDTH - 1, current_pos.x + dx))
    new_y = max(0, min(constants.VIEWPORT_HEIGHT - 1, current_pos.y + dy))
    
    return core.Position(x=new_x, y=new_y)

def create_building_sites(
    world: tcod.ecs.World, 
    start: core.Position, 
    end: core.Position, 
    zone_type: core.ZoneType,
    turf_type: Optional[core.TurfType] = None
) -> None:
    """Convert a rectangular area into individual building site entities.

    Args:
        world: The ECS world.
        start: Start position of rectangle.
        end: End position of rectangle.
        zone_type: The type of zone to create.
        turf_type: Optional turf type to apply.
    """
    coords = core.get_rectangle_coords(start, end)
    
    for x, y in coords:
        site = world.new_entity()
        site.components[core.Position] = core.Position(x=x, y=y)
        site.components[core.Zone] = core.Zone(zone_type=zone_type)
        site.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=100)
        site.components[core.Renderable] = core.Renderable(
            char=".", color=(100, 100, 100), z_index=0
        )
        if zone_type in (core.ZoneType.HITTING_BAY, core.ZoneType.DRIVING_RANGE):
            site.components[core.BallPile] = core.BallPile()
        if turf_type:
            # For Grass, start at DIRT state. For MAT, start at MATURE.
            state = core.TurfState.DIRT if turf_type == core.TurfType.GRASS else core.TurfState.MATURE
            site.components[core.Turf] = core.Turf(turf_type=turf_type, state=state)

def create_counter_sites(world: tcod.ecs.World, start: core.Position, end: core.Position) -> None:
    """Create counter building sites in a rectangular area.

    Args:
        world: The ECS world.
        start: Start position.
        end: End position.
    """
    coords = core.get_rectangle_coords(start, end)
    for x, y in coords:
        site = world.new_entity()
        site.components[core.Position] = core.Position(x=x, y=y)
        site.components[core.Counter] = core.Counter()
        site.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=50)
        site.components[core.Renderable] = core.Renderable(
            char="c", color=(150, 150, 0), z_index=5
        )

def handle_selection_input(
    world: tcod.ecs.World, cursor: tcod.ecs.Entity, event: tcod.event.KeyDown
) -> None:
    """Handle starting and finishing rectangular selections.

    Args:
        world: The ECS world.
        cursor: The cursor entity.
        event: The key down event.
    """
    manager = list(world.Q.all_of(tags=["manager"]))[0]
    
    # Toggle build modes
    if event.sym == tcod.event.KeySym.T:
        current_mode = manager.components.get(core.BuildMode, core.BuildMode.HITTING_BAY_MAT)
        if current_mode == core.BuildMode.HITTING_BAY_MAT:
            next_mode = core.BuildMode.HITTING_BAY_GRASS
            next_turf = core.TurfType.GRASS
        elif current_mode == core.BuildMode.HITTING_BAY_GRASS:
            next_mode = core.BuildMode.DRIVING_RANGE
            next_turf = None
        elif current_mode == core.BuildMode.DRIVING_RANGE:
            next_mode = core.BuildMode.COUNTER
            next_turf = None
        else:
            next_mode = core.BuildMode.HITTING_BAY_MAT
            next_turf = core.TurfType.MAT
        
        manager.components[core.BuildMode] = next_mode
        if next_turf is not None:
            manager.components[core.TurfType] = next_turf
        elif core.TurfType in manager.components:
            del manager.components[core.TurfType]
        return

    if event.sym == tcod.event.KeySym.C:
        manager.components[core.BuildMode] = core.BuildMode.COUNTER
        return

    # Hire Staff with 'H'
    if event.sym == tcod.event.KeySym.H:
        treasury = manager.components[core.Treasury]
        if treasury.balance >= constants.WORKER_HIRING_COST:
            treasury.balance -= constants.WORKER_HIRING_COST
            # Spawn new worker at entrance
            new_worker = world.new_entity()
            new_worker.components[core.Position] = core.Position(
                x=constants.ENTRANCE_POS_X, 
                y=constants.ENTRANCE_POS_Y
            )
            new_worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
            new_worker.components[core.Fatigue] = core.Fatigue(level=0)
            new_worker.components[core.Renderable] = core.Renderable(
                char="W", color=(0, 255, 255), z_index=10
            )
            new_worker.tags.add("worker")
            
            if core.MessageLog in manager.components:
                manager.components[core.MessageLog].messages.append(f"Hired a new groundskeeper for ${constants.WORKER_HIRING_COST}.")
        else:
            if core.MessageLog in manager.components:
                manager.components[core.MessageLog].messages.append("Insufficient funds to hire staff.")
        return

    # Adjust prices
    treasury = manager.components[core.Treasury]
    if event.sym == tcod.event.KeySym.PLUS or event.sym == tcod.event.KeySym.EQUALS:
        treasury.bucket_price += 5
        return
    if event.sym == tcod.event.KeySym.MINUS:
        treasury.bucket_price = max(5, treasury.bucket_price - 5)
        return
    if event.sym == tcod.event.KeySym.RIGHTBRACKET:
        treasury.premium_price += 5
        return
    if event.sym == tcod.event.KeySym.LEFTBRACKET:
        treasury.premium_price = max(5, treasury.premium_price - 5)
        return

    # Cycle placeable build mode
    if event.sym == tcod.event.KeySym.B:
        placeable_modes = [
            (core.BuildMode.PLACEABLE, core.PlaceableType.BALL_DISPENSER),
            (core.BuildMode.PLACEABLE, core.PlaceableType.BALL_WASHER),
            (core.BuildMode.PLACEABLE, core.PlaceableType.BENCH),
        ]
        current_mode = manager.components.get(core.BuildMode, core.BuildMode.HITTING_BAY_MAT)
        if current_mode == core.BuildMode.PLACEABLE:
            current_pt = manager.components.get(core.PlaceableType, core.PlaceableType.BALL_DISPENSER)
            if current_pt == core.PlaceableType.BALL_DISPENSER:
                next_mode = core.BuildMode.PLACEABLE
                next_pt = core.PlaceableType.BALL_WASHER
            elif current_pt == core.PlaceableType.BALL_WASHER:
                next_mode = core.BuildMode.PLACEABLE
                next_pt = core.PlaceableType.BENCH
            else:
                next_mode = core.BuildMode.HITTING_BAY_MAT
                next_pt = None
        else:
            next_mode = core.BuildMode.PLACEABLE
            next_pt = core.PlaceableType.BALL_DISPENSER
        manager.components[core.BuildMode] = next_mode
        if next_pt is not None:
            manager.components[core.PlaceableType] = next_pt
        elif core.PlaceableType in manager.components:
            del manager.components[core.PlaceableType]
        return

    if event.sym != tcod.event.KeySym.RETURN:
        return

    cursor_pos = cursor.components[core.Position]

    if core.SelectionStart not in manager.components:
        # Start selection
        manager.components[core.SelectionStart] = core.SelectionStart(pos=cursor_pos)
    else:
        # Finish selection
        start_pos = manager.components[core.SelectionStart].pos
        build_mode = manager.components.get(core.BuildMode, core.BuildMode.HITTING_BAY_MAT)
        
        if build_mode == core.BuildMode.COUNTER:
            create_counter_sites(world, start_pos, cursor_pos)
        elif build_mode == core.BuildMode.DRIVING_RANGE:
            create_building_sites(world, start_pos, cursor_pos, core.ZoneType.DRIVING_RANGE)
        elif build_mode == core.BuildMode.PLACEABLE:
            placeable_type = manager.components.get(core.PlaceableType, core.PlaceableType.BALL_DISPENSER)
            placeable_pos = cursor_pos
            site = world.new_entity()
            site.components[core.Position] = placeable_pos
            site.components[core.Placeable] = core.Placeable(placeable_type=placeable_type)
            effort_map = {
                core.PlaceableType.BALL_DISPENSER: constants.PLACEABLE_EFFORT_DISPENSER,
                core.PlaceableType.BALL_WASHER: constants.PLACEABLE_EFFORT_WASHER,
                core.PlaceableType.BENCH: constants.PLACEABLE_EFFORT_BENCH,
            }
            site.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=effort_map.get(placeable_type, 50))
            char_map = {
                core.PlaceableType.BALL_DISPENSER: ("D", (0, 200, 200)),
                core.PlaceableType.BALL_WASHER: ("W", (150, 150, 255)),
                core.PlaceableType.BENCH: ("b", (139, 90, 43)),
            }
            char, color = char_map.get(placeable_type, ("?", (200, 200, 200)))
            site.components[core.Renderable] = core.Renderable(char=char, color=color, z_index=3)
        else:
            turf_type = core.TurfType.MAT if build_mode == core.BuildMode.HITTING_BAY_MAT else core.TurfType.GRASS
            create_building_sites(world, start_pos, cursor_pos, core.ZoneType.HITTING_BAY, turf_type)
            
        del manager.components[core.SelectionStart]

def setup_tcod() -> tcod.tileset.Tileset:
    """Load the tileset for TCOD.

    Returns:
        The loaded TCOD tileset.
    """
    return tcod.tileset.load_tilesheet(
        "data/dejavu10x10_gs_tc.png", 32, 8, tcod.tileset.CHARMAP_TCOD
    )


def run_headless(ticks: int = 500) -> None:
    """Run the simulation headlessly for a number of ticks without rendering.

    Args:
        ticks: Number of simulation ticks to run.
    """
    world = init_world()
    rendering_system = rendering.RenderingSystem()
    movement_system = movement.MovementSystem()
    fatigue_system = fatigue.FatigueSystem()
    construction_system = construction.ConstructionSystem()
    task_assignment_system = task_assignment.TaskAssignmentSystem()
    selection_system = task_assignment.SelectionSystem()
    golfer_spawn_system = golfer_ai.GolferSpawnSystem(interval=constants.GOLFER_SPAWN_INTERVAL)
    golfer_ai_system = golfer_ai.GolferAISystem()
    economy_system = golfer_ai.EconomySystem()
    session_system = golfer_ai.SessionSystem()
    turf_system = turf.TurfSystem()
    validation_system = validation.ProShopValidationSystem()
    ball_collection_system = ball_collection.BallCollectionSystem()
    placeable_system = placeables.PlaceableSystem()
    wage_system = wages.WageSystem()
    satisfaction_system = satisfaction.SatisfactionSystem()
    golfer_needs_system = golfer_needs.GolferNeedsSystem()
    logging_system = logging.LoggingSystem()

    manager = list(world.Q.all_of(tags=["manager"]))[0]

    for t in range(ticks):
        selection_system.update(world)
        golfer_spawn_system.update(world)
        golfer_ai_system.update(world)
        task_assignment_system.update(world)
        construction_system.update(world)
        turf_system.update(world)
        validation_system.update(world)
        ball_collection_system.update(world)
        placeable_system.update(world)
        movement_system.update(world)
        fatigue_system.update(world)
        economy_system.update(world)
        wage_system.update(world)
        session_system.update(world)
        golfer_ai.cleanup_destroyed_entities(world)
        satisfaction_system.update(world)
        golfer_needs_system.update(world)

    treasury = manager.components[core.Treasury]
    tracker = manager.components.get(core.SatisfactionTracker)
    workers = list(world.Q.all_of(components=[core.Worker]))
    golfers = list(world.Q.all_of(tags=["golfer"]))

    print(f"=== Headless Run Complete ({ticks} ticks) ===")
    print(f"Treasury: ${treasury.balance}")
    print(f"Workers: {len(workers)}")
    print(f"Active golfers: {len(golfers)}")
    if tracker and tracker.total_golfers > 0:
        avg = tracker.total_rating / tracker.total_golfers
        print(f"Avg satisfaction: {avg:.1f}/80")
    if core.MessageLog in manager.components:
        for msg in manager.components[core.MessageLog].messages[-5:]:
            print(f"  {msg}")

def main() -> None:
    """Main entry point - parses args and launches graphical or headless mode."""
    parser = argparse.ArgumentParser(description="Golf Range Management Sim")
    parser.add_argument("--headless", action="store_true", help="Run without display (simulation only)")
    parser.add_argument("--ticks", type=int, default=500, help="Number of ticks for headless mode (default: 500)")
    parser.add_argument("--scale", type=int, default=constants.SCALE, help=f"Display scale factor (default: {constants.SCALE})")
    args = parser.parse_args()

    if args.headless:
        run_headless(ticks=args.ticks)
        return

    # Setup the TCOD window
    tileset = setup_tcod()
    
    world = init_world()
    rendering_system = rendering.RenderingSystem()
    ui_rendering_system = rendering.UIRenderingSystem()
    movement_system = movement.MovementSystem()
    fatigue_system = fatigue.FatigueSystem()
    construction_system = construction.ConstructionSystem()
    task_assignment_system = task_assignment.TaskAssignmentSystem()
    selection_system = task_assignment.SelectionSystem()
    golfer_spawn_system = golfer_ai.GolferSpawnSystem(interval=constants.GOLFER_SPAWN_INTERVAL)
    golfer_ai_system = golfer_ai.GolferAISystem()
    economy_system = golfer_ai.EconomySystem()
    session_system = golfer_ai.SessionSystem()
    turf_system = turf.TurfSystem()
    validation_system = validation.ProShopValidationSystem()
    ball_collection_system = ball_collection.BallCollectionSystem()
    placeable_system = placeables.PlaceableSystem()
    wage_system = wages.WageSystem()
    floating_indicator_system = rendering.FloatingIndicatorSystem()
    logging_system = logging.LoggingSystem()
    satisfaction_system = satisfaction.SatisfactionSystem()
    golfer_needs_system = golfer_needs.GolferNeedsSystem()
    
    # Identify key entities
    cursor = list(world.Q.all_of(tags=["cursor"]))[0]
    manager = list(world.Q.all_of(tags=["manager"]))[0]
    
    tick = 0
    with tcod.context.new(
        columns=constants.SCREEN_WIDTH,
        rows=constants.SCREEN_HEIGHT,
        tileset=tileset,
        title="Golf Range Management Sim",
        vsync=True,
        width=constants.SCREEN_WIDTH * tileset.tile_width * args.scale,
        height=constants.SCREEN_HEIGHT * tileset.tile_height * args.scale,
    ) as context:
        root_console = tcod.console.Console(constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT)
        viewport_console = tcod.console.Console(constants.VIEWPORT_WIDTH, constants.VIEWPORT_HEIGHT)
        
        while True:
            root_console.clear()
            viewport_console.clear()
            
            # Update systems
            selection_system.update(world)
            golfer_spawn_system.update(world)
            golfer_ai_system.update(world)
            task_assignment_system.update(world)
            construction_system.update(world)
            turf_system.update(world)
            validation_system.update(world)
            ball_collection_system.update(world)
            placeable_system.update(world)
            floating_indicator_system.update(world)
            movement_system.update(world)
            fatigue_system.update(world)
            economy_system.update(world)
            wage_system.update(world)
            session_system.update(world)
            golfer_ai.cleanup_destroyed_entities(world)
            satisfaction_system.update(world)
            golfer_needs_system.update(world)
            
            # Render world to viewport
            rendering_system.update(world, viewport_console)
            
            # Visualize selection rectangle in viewport
            if core.SelectionStart in manager.components:
                start_pos = manager.components[core.SelectionStart].pos
                end_pos = cursor.components[core.Position]
                for x, y in core.get_rectangle_coords(start_pos, end_pos):
                    if 0 <= x < viewport_console.width and 0 <= y < viewport_console.height:
                        viewport_console.rgb["bg"][y, x] = (100, 100, 0)
            
            # Render UI to root
            ui_rendering_system.update(world, root_console, tick)
            
            # Blit viewport to root
            viewport_console.blit(root_console, 0, 0)
            
            tick += 1
            
            context.present(root_console)
            
            for event in tcod.event.wait(0.1): # Wait with timeout to allow auto-ticks
                if isinstance(event, tcod.event.Quit):
                    raise SystemExit()
                elif isinstance(event, tcod.event.KeyDown):
                    if event.sym == tcod.event.KeySym.ESCAPE:
                        raise SystemExit()
                    # Save/Load
                    if event.sym == tcod.event.KeySym.F5:
                        save_path = os.path.join(constants.SAVE_DIRECTORY, "quicksave.dat")
                        save_load.save_world(world, save_path)
                        if core.MessageLog in manager.components:
                            manager.components[core.MessageLog].messages.append(f"Game saved to {save_path}.")
                        continue
                    if event.sym == tcod.event.KeySym.F9:
                        save_path = os.path.join(constants.SAVE_DIRECTORY, "quicksave.dat")
                        if os.path.exists(save_path):
                            world = save_load.load_world(save_path)
                            cursor = list(world.Q.all_of(tags=["cursor"]))[0]
                            manager = list(world.Q.all_of(tags=["manager"]))[0]
                            if core.MessageLog in manager.components:
                                manager.components[core.MessageLog].messages.append("Game loaded.")
                        continue
                    # Handle cursor movement
                    cursor.components[core.Position] = handle_cursor_movement(
                        cursor.components[core.Position], event
                    )
                    # Handle selection
                    handle_selection_input(world, cursor, event)

if __name__ == "__main__":
    main()
