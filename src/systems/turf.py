import tcod.ecs
import numpy as np
from src.components.core import Turf, Identity, IdentityComponent, Position, Renderable

def turf_system(world: tcod.ecs.Registry):
    """
    Decays turf health on tiles that have someone standing on them.
    """
    # 1. Find all occupied tiles
    occupants = world.Q.all_of(components=[Position, IdentityComponent])
    
    occupied_positions = {}
    for occ in occupants:
        if occ.components[IdentityComponent] in [Identity.STAFF, Identity.GOLFER]:
            pos = occ.components[Position]
            occupied_positions[pos] = occ

    # 2. Update turf health for tiles at those positions
    for tile in world.Q.all_of(components=[Position, Turf]):
        pos = tile.components[Position]
        if pos in occupied_positions:
            # Decay turf
            current = tile.components[Turf]
            # 0.05 decay per tick while occupied
            tile.components[Turf] = max(0.0, current - 0.05)
            
            # Change color based on wear (Green -> Brown)
            health = tile.components[Turf]
            # (R, G, B)
            # Pristine: (34, 139, 34) - ForestGreen
            # Dirt: (139, 69, 19) - SaddleBrown
            r = int(34 + (139 - 34) * (1.0 - health))
            g = int(139 + (69 - 139) * (1.0 - health))
            b = int(34 + (19 - 34) * (1.0 - health))
            
            if Renderable in tile.components:
                char, _ = tile.components[Renderable]
                tile.components[Renderable] = (char, (r, g, b))
