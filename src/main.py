"""Main entry point for the Golf Range Management Sim."""

from enum import Enum, auto
from typing import Optional, List, Tuple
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
from src.systems import turf
from src.systems import validation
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
    
    # Create a starting worker
    worker = world.new_entity()
    worker.components[core.Position] = core.Position(x=10, y=10)
    worker.components[core.Renderable] = core.Renderable(
        char="W", color=(0, 255, 255), z_index=10
    )
    worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
    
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
        else:
            next_mode = core.BuildMode.HITTING_BAY_MAT
            next_turf = core.TurfType.MAT
        
        manager.components[core.BuildMode] = next_mode
        manager.components[core.TurfType] = next_turf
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

def main() -> None:
    """Main application loop."""
    # Setup the TCOD window
    tileset = setup_tcod()
    
    world = init_world()
    rendering_system = rendering.RenderingSystem()
    ui_rendering_system = rendering.UIRenderingSystem()
    movement_system = movement.MovementSystem()
    construction_system = construction.ConstructionSystem()
    task_assignment_system = task_assignment.TaskAssignmentSystem()
    selection_system = task_assignment.SelectionSystem()
    golfer_spawn_system = golfer_ai.GolferSpawnSystem(interval=constants.GOLFER_SPAWN_INTERVAL)
    golfer_ai_system = golfer_ai.GolferAISystem()
    economy_system = golfer_ai.EconomySystem()
    session_system = golfer_ai.SessionSystem()
    turf_system = turf.TurfSystem()
    validation_system = validation.ProShopValidationSystem()
    floating_indicator_system = rendering.FloatingIndicatorSystem()
    logging_system = logging.LoggingSystem()
    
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
            floating_indicator_system.update(world)
            movement_system.update(world)
            economy_system.update(world)
            session_system.update(world)
            golfer_ai.cleanup_destroyed_entities(world)
            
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
                    # Handle cursor movement
                    cursor.components[core.Position] = handle_cursor_movement(
                        cursor.components[core.Position], event
                    )
                    # Handle selection
                    handle_selection_input(world, cursor, event)

if __name__ == "__main__":
    main()
