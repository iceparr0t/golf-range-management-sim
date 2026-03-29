import tcod
from src.components.core import Position, Name, Identity, IdentityComponent, BuildingProgress, ActiveTask, TaskDefinition, UNASSIGNED, Renderable, Area, Turf, ChildOf, Layer
from src.systems.construction import construction_system
from src.systems.task_assignment import task_assignment_system
from src.systems.rendering import rendering_system
from src.systems.movement import movement_system
from src.systems.turf import turf_system

def create_area(x, y, w, h):
    return {(x + i, y + j) for i in range(w) for j in range(h)}

def main():
    # Initialize ECS World
    world = tcod.ecs.Registry()

    # 1. Create several building sites (Area-Based Tasks)
    for i in range(2):
        stall_pos = (5 + i*15, 5)
        stall = world.new_entity()
        stall.components[Name] = f"Stall {chr(65+i)}"
        stall.components[Position] = stall_pos
        stall.components[IdentityComponent] = Identity.SITE
        stall.components[BuildingProgress] = (0, 5)
        stall.components[TaskDefinition] = ("BUILD", stall)
        stall.components[Layer] = 1 # Sites/Stalls above tiles
        stall.components[Renderable] = ("?", (255, 255, 0))
        stall.tags.add(UNASSIGNED)
        
        # Create Child Tiles for this Stall
        stall_tiles = []
        for x, y in create_area(stall_pos[0], stall_pos[1], 3, 3):
            tile = world.new_entity()
            tile.components[Position] = (x, y)
            tile.components[Turf] = 1.0 # Fresh grass
            tile.components[IdentityComponent] = Identity.BUILDING # Part of the building
            tile.components[Renderable] = (".", (34, 139, 34)) # Green dot
            tile.components[Layer] = 0 # Tiles at the bottom
            tile.relation_tag[ChildOf] = stall
            stall_tiles.append((x, y))
            
        stall.components[Area] = set(stall_tiles)

    # 2. Create two workers
    worker1 = world.new_entity()
    worker1.components[Name] = "Bob"
    worker1.components[Position] = (2, 2)
    worker1.components[IdentityComponent] = Identity.STAFF
    worker1.components[Renderable] = ("W", (0, 255, 255)) # Green 'W' for workers
    worker1.components[Layer] = 2 # Workers on top

    worker2 = world.new_entity()
    worker2.components[Name] = "Alice"
    worker2.components[Position] = (30, 15)
    worker2.components[IdentityComponent] = Identity.STAFF
    worker2.components[Renderable] = ("W", (255, 0, 255))
    worker2.components[Layer] = 2
    
    print(f"Starting simulation with 3 tasks and 2 workers.")

    # 3. Run simulation
    for tick in range(10):
        print(f"\n--- Tick {tick} ---")
        # First, assign idle workers to tasks
        task_assignment_system(world)
        # Second, move workers toward their tasks
        movement_system(world)
        # Then, progress construction
        construction_system(world)
        # Update turf wear
        turf_system(world)
        # Finally, render the world
        rendering_system(world, width=40, height=20)

if __name__ == "__main__":
    main()
