"""System for managing golfer secondary needs (thirst-driven purchases)."""

import random
import tcod.ecs
from src.components import core
from src import constants


class GolferNeedsSystem:
    """System that processes golfer secondary purchase behavior."""

    def update(self, world: tcod.ecs.World) -> None:
        """Check leaving golfers for thirst and process secondary purchases.

        Args:
            world: The ECS world.
        """
        manager = list(world.Q.all_of(tags=["manager"]))[0]

        for entity in world.Q.all_of(components=[core.Position, core.Golfer]).none_of(tags=["destroyed"]):
            golfer = entity.components[core.Golfer]

            if golfer.state == core.GolferState.LEAVING:
                self._handle_leaving_with_needs(world, entity, golfer, manager)
            elif golfer.state == core.GolferState.SECONDARY_PURCHASE:
                self._handle_secondary_purchase(world, entity, golfer, manager)

    def _handle_leaving_with_needs(
        self, world: tcod.ecs.World, entity: tcod.ecs.Entity,
        golfer: core.Golfer, manager: tcod.ecs.Entity
    ) -> None:
        """Check if a leaving golfer wants a secondary purchase.

        Args:
            world: The ECS world.
            entity: The golfer entity.
            golfer: The Golfer component.
            manager: The manager entity.
        """
        if core.GolferNeeds not in entity.components:
            return

        needs = entity.components[core.GolferNeeds]
        if needs.purchased_secondary:
            return

        if needs.thirst < constants.THIRST_PURCHASE_THRESHOLD:
            return

        if core.Task in entity.components:
            return

        counters = []
        for counter in world.Q.all_of(components=[core.Position, core.Counter]):
            pos = counter.components[core.Position]
            is_operational = False
            for shop_tile in world.Q.all_of(components=[core.Position, core.Zone], tags=["operational"]):
                s_pos = shop_tile.components[core.Position]
                if s_pos.x == pos.x and s_pos.y == pos.y:
                    is_operational = True
                    break
            if is_operational and "staffed" in counter.tags:
                counters.append(counter)

        if not counters:
            return

        target = counters[0]
        target_pos = target.components[core.Position]

        entity.components[core.Task] = core.Task(
            target_x=target_pos.x,
            target_y=target_pos.y + 1,
            reach=0
        )
        golfer.state = core.GolferState.SECONDARY_PURCHASE

    def _handle_secondary_purchase(
        self, world: tcod.ecs.World, entity: tcod.ecs.Entity,
        golfer: core.Golfer, manager: tcod.ecs.Entity
    ) -> None:
        """Process a golfer making a secondary purchase at a counter.

        Args:
            world: The ECS world.
            entity: The golfer entity.
            golfer: The Golfer component.
            manager: The manager entity.
        """
        if "paid_secondary" in entity.tags:
            return

        pos = entity.components[core.Position]

        for counter in world.Q.all_of(components=[core.Position, core.Counter]):
            c_pos = counter.components[core.Position]
            if c_pos.x == pos.x and c_pos.y == pos.y - 1:
                if "staffed" in counter.tags:
                    treasury = manager.components[core.Treasury]
                    amount = treasury.premium_price
                    treasury.balance += amount

                    needs = entity.components.get(core.GolferNeeds)
                    if needs:
                        needs.purchased_secondary = True

                    entity.tags.add("paid_secondary")

                    if core.MessageLog in manager.components:
                        manager.components[core.MessageLog].messages.append(
                            f"Golfer purchased a premium item for ${amount}."
                        )

                    if core.Task in entity.components:
                        del entity.components[core.Task]

                    golfer.state = core.GolferState.LEAVING
                    break
