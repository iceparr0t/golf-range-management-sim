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
        # Find all operational pro-shop tiles
        shop_tiles = []
        for entity in world.Q.all_of(components=[core.Position, core.Zone]):
            if entity.components[core.Zone].zone_type == core.ZoneType.PRO_SHOP:
                shop_tiles.append(entity)

        # Map finished counters
        finished_counters = set()
        for entity in world.Q.all_of(components=[core.Position, core.Counter]):
            if core.BuildingSite in entity.components and not entity.components[core.BuildingSite].is_complete:
                continue
            pos = entity.components[core.Position]
            finished_counters.add((pos.x, pos.y))

        # Check if ANY shop tile has a counter
        has_counter = False
        for tile in shop_tiles:
            t_pos = tile.components[core.Position]
            if (t_pos.x, t_pos.y) in finished_counters:
                has_counter = True
                break

        # Validate Pro Shop zones
        for entity in shop_tiles:
            # If a tile has a BuildingSite that isn't finished, it's not operational
            if core.BuildingSite in entity.components and not entity.components[core.BuildingSite].is_complete:
                if "operational" in entity.tags:
                    entity.tags.remove("operational")
                continue

            pos = entity.components[core.Position]
            
            # 2. Check for enclosure (Walls/Doors at all 4 cardinal directions)
            # A tile is enclosed if all its cardinal neighbors are EITHER barriers OR other shop tiles.
            is_enclosed = True
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                target_pos = (pos.x + dx, pos.y + dy)
                if target_pos not in barriers:
                    # Is the neighbor another pro-shop tile?
                    neighbor_is_shop = False
                    for other_tile in shop_tiles:
                        o_pos = other_tile.components[core.Position]
                        if o_pos.x == target_pos[0] and o_pos.y == target_pos[1]:
                            neighbor_is_shop = True
                            break
                    
                    if not neighbor_is_shop:
                        is_enclosed = False
                        break
            
            if has_counter and is_enclosed:
                entity.tags.add("operational")
            else:
                if "operational" in entity.tags:
                    entity.tags.remove("operational")
