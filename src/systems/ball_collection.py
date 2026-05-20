"""System for ball pile accumulation and worker collection."""

import tcod.ecs
from src.components import core
from src import constants


class BallCollectionSystem:
    """System responsible for accumulating balls at bays and assigning collection tasks."""

    def update(self, world: tcod.ecs.World) -> None:
        """Process ball accumulation and collection task assignment.

        Args:
            world: The ECS world.
        """
        self._accumulate_balls(world)
        self._assign_collection_tasks(world)
        self._collect_balls(world)

    def _accumulate_balls(self, world: tcod.ecs.World) -> None:
        """Add balls to piles at bays where golfers are hitting.

        Args:
            world: The ECS world.
        """
        for golfer_entity in world.Q.all_of(components=[core.Golfer, core.UsageTimer]).none_of(tags=["destroyed"]):
            golfer = golfer_entity.components[core.Golfer]
            if golfer.state != core.GolferState.HITTING:
                continue

            if core.UsageTimer in golfer_entity.relation_tag:
                bay = golfer_entity.relation_tag[core.UsageTimer]
                if core.BallPile in bay.components:
                    pile = bay.components[core.BallPile]
                    max_cap = pile.max_capacity if pile.max_capacity > 0 else constants.BALL_PILE_MAX
                    if pile.count < max_cap:
                        pile.count = min(max_cap, pile.count + constants.BALL_ACCUMULATION_RATE)
                    if "ball_collection_target" not in bay.tags and pile.count >= constants.BALL_COLLECTION_THRESHOLD:
                        bay.tags.add("ball_collection_target")

    def _assign_collection_tasks(self, world: tcod.ecs.World) -> None:
        """Assign idle workers to collect balls from piles above threshold.

        Args:
            world: The ECS world.
        """
        idle_workers = [
            w for w in list(world.Q.all_of(components=[core.Worker, core.Fatigue]).none_of(components=[core.Task]))
            if w.components[core.Worker].state != core.WorkerState.NEEDS_REST
        ]

        collection_targets = list(world.Q.all_of(components=[core.Position, core.BallPile], tags=["ball_collection_target"]))

        for worker, target in zip(idle_workers, collection_targets):
            target_pos = target.components[core.Position]
            worker.components[core.Task] = core.Task(
                target_x=target_pos.x,
                target_y=target_pos.y,
                reach=0
            )
            worker.components[core.Worker].state = core.WorkerState.MOVING

    def _collect_balls(self, world: tcod.ecs.World) -> None:
        """Workers at collection points clear the ball pile and refill dispensers.

        Args:
            world: The ECS world.
        """
        for worker in world.Q.all_of(components=[core.Worker, core.Position, core.Task]):
            if core.Fatigue not in worker.components:
                continue
            task = worker.components[core.Task]
            pos = worker.components[core.Position]

            if pos.x == task.target_x and pos.y == task.target_y:
                for bay in world.Q.all_of(components=[core.Position, core.BallPile], tags=["ball_collection_target"]):
                    bay_pos = bay.components[core.Position]
                    if bay_pos.x == pos.x and bay_pos.y == pos.y:
                        pile = bay.components[core.BallPile]

                        # Find nearest dispenser needing refill
                        nearest_dispenser = None
                        nearest_dist = 999
                        for disp in world.Q.all_of(components=[core.Position, core.Placeable]):
                            d_placeable = disp.components[core.Placeable]
                            if d_placeable.placeable_type != core.PlaceableType.BALL_DISPENSER:
                                continue
                            if d_placeable.ball_count >= d_placeable.max_balls:
                                continue
                            d_pos = disp.components[core.Position]
                            dist = max(abs(d_pos.x - pos.x), abs(d_pos.y - pos.y))
                            if dist < nearest_dist:
                                nearest_dist = dist
                                nearest_dispenser = disp

                        if nearest_dispenser:
                            d_placeable = nearest_dispenser.components[core.Placeable]
                            refill_amount = min(constants.DISPENSER_REFILL_AMOUNT, d_placeable.max_balls - d_placeable.ball_count)
                            d_placeable.ball_count += refill_amount
                            d_placeable.operational = True

                        pile.count = 0
                        bay.tags.discard("ball_collection_target")
                        break

                del worker.components[core.Task]
                worker.components[core.Worker].state = core.WorkerState.IDLE
