import numpy as np
import tcod.ecs
from src.components.core import Position, Renderable, Name, Area, Layer

def rendering_system(world: tcod.ecs.Registry, width: int = 40, height: int = 20):
    """
    Renders the current world state to an ASCII grid.
    """
    # Create an empty grid
    grid = np.full((height, width), " ", dtype=str)
    
    # 1. Fetch entities and sort by layer
    entities = list(world.Q.all_of(components=[Renderable]))
    entities.sort(key=lambda e: e.components.get(Layer, 0))
    
    for entity in entities:
        char, color = entity.components[Renderable]
        
        # Determine coordinates to render
        coords = []
        if Area in entity.components:
            coords = list(entity.components[Area])
        elif Position in entity.components:
            coords = [entity.components[Position]]
            
        for x, y in coords:
            if 0 <= x < width and 0 <= y < height:
                grid[y, x] = char
            
    # 2. Print the grid
    print("-" * (width + 2))
    for row in grid:
        print("|" + "".join(row) + "|")
    print("-" * (width + 2))
    
    # 3. Print entity status below
    print("\nEntity Status:")
    for entity in world.Q.all_of(components=[Name]):
        name = entity.components[Name]
        pos = entity.components.get(Position, "N/A")
        print(f"- {name} at {pos}")
