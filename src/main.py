"""Main entry point for the Golf Range Management Sim."""

from typing import Optional, List, Tuple
import tcod
import tcod.ecs
import tcod.event
from src.components import core
from src.systems.rendering import RenderingSystem
from src.systems.movement import MovementSystem

def init_world() -> tcod.ecs.World:
    """Initialize the ECS world and populate it with starting entities.

    Returns:
        The initialized TCOD ECS world.
    """
    world = tcod.ecs.World()
    
    # Create a global manager entity
    manager = world.new_entity()
    manager.tags.add("manager")
    
    # Create a starting worker
    worker = world.new_entity()
    worker.components[core.Position] = core.Position(x=10, y=10)
    worker.components[core.Renderable] = core.Renderable(
        char="W", color=(0, 255, 255)
    )
    worker.components[core.Worker] = core.Worker(state=core.WorkerState.MOVING)
    worker.components[core.Task] = core.Task(target_x=70, target_y=40)
    
    # Create the player cursor
    cursor = world.new_entity()
    cursor.components[core.Position] = core.Position(x=40, y=25)
    cursor.components[core.Renderable] = core.Renderable(
        char="X", color=(255, 255, 0)
    )
    cursor.tags.add("cursor")
    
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
    
    return core.Position(x=current_pos.x + dx, y=current_pos.y + dy)

def handle_selection_input(
    world: tcod.ecs.World, cursor: tcod.ecs.Entity, event: tcod.event.KeyDown
) -> None:
    """Handle starting and finishing rectangular selections.

    Args:
        world: The ECS world.
        cursor: The cursor entity.
        event: The key down event.
    """
    if event.sym != tcod.event.KeySym.RETURN:
        return

    manager = list(world.Q.all_of(tags=["manager"]))[0]
    cursor_pos = cursor.components[core.Position]

    if core.SelectionStart not in manager.components:
        # Start selection
        manager.components[core.SelectionStart] = core.SelectionStart(pos=cursor_pos)
    else:
        # Finish selection
        # For now, just clear it. Track 02 Phase 2 will add the logic to spawn tasks.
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
    rendering_system = RenderingSystem()
    movement_system = MovementSystem()
    
    # Identify key entities
    cursor = list(world.Q.all_of(tags=["cursor"]))[0]
    manager = list(world.Q.all_of(tags=["manager"]))[0]
    
    with tcod.context.new(
        columns=80,
        rows=50,
        tileset=tileset,
        title="Golf Range Management Sim",
        vsync=True,
    ) as context:
        root_console = tcod.console.Console(80, 50)
        
        while True:
            root_console.clear()
            
            # Update systems
            movement_system.update(world)
            rendering_system.update(world, root_console)
            
            # Visualize selection rectangle if active
            if core.SelectionStart in manager.components:
                start_pos = manager.components[core.SelectionStart].pos
                end_pos = cursor.components[core.Position]
                for x, y in core.get_rectangle_coords(start_pos, end_pos):
                    if 0 <= x < root_console.width and 0 <= y < root_console.height:
                        root_console.rgb["bg"][y, x] = (100, 100, 0)
            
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
