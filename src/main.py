import tcod
import tcod.ecs
from src.components.core import Position, Renderable, Worker, WorkerState, Task
from src.systems.rendering import RenderingSystem
from src.systems.movement import MovementSystem

def init_world() -> tcod.ecs.World:
    """Initialize the ECS world and populate it with starting entities."""
    world = tcod.ecs.World()
    
    # Create a starting worker
    worker = world.new_entity()
    worker.components[Position] = Position(x=10, y=10)
    worker.components[Renderable] = Renderable(char="W", color=(0, 255, 255))
    worker.components[Worker] = Worker(state=WorkerState.MOVING)
    worker.components[Task] = Task(target_x=70, target_y=40)
    
    return world

def setup_tcod() -> tcod.tileset.Tileset:
    """Load the tileset for TCOD."""
    return tcod.tileset.load_tilesheet(
        "data/dejavu10x10_gs_tc.png", 32, 8, tcod.tileset.CHARMAP_TCOD
    )

def main() -> None:
    # Setup the TCOD window
    tileset = setup_tcod()
    
    world = init_world()
    rendering_system = RenderingSystem()
    movement_system = MovementSystem()
    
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
            
            context.present(root_console)
            
            for event in tcod.event.wait(0.1): # Wait with timeout to allow auto-ticks
                if isinstance(event, tcod.event.Quit):
                    raise SystemExit()
                elif isinstance(event, tcod.event.KeyDown):
                    if event.sym == tcod.event.KeySym.ESCAPE:
                        raise SystemExit()

if __name__ == "__main__":
    main()
