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

            rating = self._compute_rating(entity)
            tracker.total_rating += rating
            tracker.total_golfers += 1

    def _compute_rating(self, entity: tcod.ecs.Entity) -> float:
        """Compute a satisfaction rating for a departing golfer.

        A golfer who completed their full session gets a high rating.
        A golfer who barely hit gets a lower rating.

        Args:
            entity: The golfer entity.

        Returns:
            A rating from 0 to 100.
        """
        if core.UsageTimer in entity.components:
            timer = entity.components[core.UsageTimer]
            if timer.remaining <= 0:
                return 80.0
            ratio = 1.0 - (timer.remaining / constants.GOLFER_HITTING_DURATION)
            return max(0.0, ratio * 80.0)

        return 50.0
