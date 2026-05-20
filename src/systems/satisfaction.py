"""System for tracking golfer satisfaction on departure."""

import tcod.ecs
from src.components import core
from src import constants


class SatisfactionSystem:
    """System that rates departing golfers and updates the satisfaction tracker."""

    def update(self, world: tcod.ecs.World) -> None:
        """Evaluate departing golfers and add their rating to the tracker.

        Args:
            world: The ECS world.
        """
        manager = list(world.Q.all_of(tags=["manager"]))[0]

        if core.SatisfactionTracker not in manager.components:
            return

        tracker = manager.components[core.SatisfactionTracker]

        for entity in list(world.Q.all_of(components=[core.Position, core.Golfer]).none_of(tags=["satisfaction_counted"])):
            golfer = entity.components[core.Golfer]

            if golfer.state != core.GolferState.LEAVING:
                continue

            entity.tags.add("satisfaction_counted")

            rating = self._compute_rating(world, entity)
            tracker.total_rating += rating
            tracker.total_golfers += 1

    def _compute_rating(self, world: tcod.ecs.World, entity: tcod.ecs.Entity) -> float:
        """Compute a satisfaction rating for a departing golfer.

        A golfer who completed their full session gets a high rating.
        A golfer who barely hit gets a lower rating.

        Args:
            world: The ECS world.
            entity: The golfer entity.

        Returns:
            A rating from 0 to 100.
        """
        if core.UsageTimer in entity.components:
            timer = entity.components[core.UsageTimer]
            if timer.remaining <= 0:
                rating = 80.0
            else:
                ratio = 1.0 - (timer.remaining / constants.GOLFER_HITTING_DURATION)
                rating = max(0.0, ratio * 80.0)

            # Check for dispenser availability penalty
            if core.UsageTimer in entity.relation_tag:
                bay = entity.relation_tag[core.UsageTimer]
                if core.Position in bay.components:
                    bay_pos = bay.components[core.Position]
                    has_dispenser = False
                    for disp in world.Q.all_of(components=[core.Position, core.Placeable]):
                        if disp.components[core.Placeable].placeable_type == core.PlaceableType.BALL_DISPENSER:
                            d_pos = disp.components[core.Position]
                            if max(abs(d_pos.x - bay_pos.x), abs(d_pos.y - bay_pos.y)) <= 2:
                                if disp.components[core.Placeable].operational and disp.components[core.Placeable].ball_count > 0:
                                    has_dispenser = True
                                    break
                    if not has_dispenser:
                        rating -= 10

            return rating

        return 50.0
