"""System for validating structural requirements of Pro Shops."""

import tcod.ecs
from src.components import core

class ProShopValidationSystem:
    """System responsible for checking if Pro Shops meet structural requirements."""

    def update(self, world: tcod.ecs.World) -> None:
        """Validate all Pro Shop zones.

        Args:
            world: The TCOD ECS world.
        """
        # Map positions to wall/door presence
        barriers = set()
        for entity in world.Q.all_of(components=[core.Position, core.Renderable]):
            # Wall Check
            if entity.components[core.Renderable].char == "#":
                # Check it's NOT a Mat turf
                if core.Turf in entity.components and entity.components[core.Turf].turf_type == core.TurfType.MAT:
                    continue
                pos = entity.components[core.Position]
                barriers.add((pos.x, pos.y))
            # Door Check
            elif "door" in entity.tags or entity.components[core.Renderable].char == "+":
                pos = entity.components[core.Position]
                barriers.add((pos.x, pos.y))

        # Map positions to Counter presence
        counters = set()
        for entity in world.Q.all_of(components=[core.Position, core.Counter]):
            # Only finished counters?
            if core.BuildingSite in entity.components and not entity.components[core.BuildingSite].is_complete:
                continue
            pos = entity.components[core.Position]
            counters.add((pos.x, pos.y))

        # Validate Pro Shop zones
        # Group tiles by Zone ID if they exist, or just check each tile.
        # Since we don't have Zone IDs yet, let's just check each tile's immediate neighbors.
        for entity in world.Q.all_of(components=[core.Position, core.Zone]):
            if entity.components[core.Zone].zone_type != core.ZoneType.PRO_SHOP:
                continue
            
            # For now, if a tile has a BuildingSite that isn't finished, it's not operational
            if core.BuildingSite in entity.components and not entity.components[core.BuildingSite].is_complete:
                if "operational" in entity.tags:
                    entity.tags.remove("operational")
                continue

            pos = entity.components[core.Position]
            
            # 1. Check for Counter at this position
            has_counter = (pos.x, pos.y) in counters
            
            # 2. Check for enclosure (Walls/Doors at all 4 cardinal directions)
            is_enclosed = True
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                if (pos.x + dx, pos.y + dy) not in barriers:
                    is_enclosed = False
                    break
            
            if has_counter and is_enclosed:
                entity.tags.add("operational")
            else:
                if "operational" in entity.tags:
                    entity.tags.remove("operational")
