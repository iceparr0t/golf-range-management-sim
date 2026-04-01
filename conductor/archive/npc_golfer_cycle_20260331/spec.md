# Track 03 Specification: NPC Golfer Cycle & Basic Economy

## Goal
Introduce NPC golfers who enter the facility, pay for buckets at a Pro-Shop, use Hitting Bays, and then leave. This establishes the game's core economic engine.

## Scope
- **NPC Spawning**: Create a system that occasionally spawns "Golfer" entities at the edge of the map.
- **Facility Economy**: Implement a `Treasury` component on the global manager to track funds.
- **Service Points**: 
    - **Pro-Shop**: A zone where golfers go to "Pay" (add money to Treasury).
    - **Hitting Bay**: A zone where golfers go to perform a "Hitting" action for a duration.
- **State Machine**: Implement simple AI states for golfers (Entering -> Paying -> Hitting -> Leaving).

## Components
- `Golfer`: Tag identifying the entity as a customer.
- `Treasury`: `balance: int` (Stored on the `manager` entity).
- `UsageTimer`: `remaining: int` (For tracking time spent in bays).
- `PaymentArea`: Tag for Pro-Shop sites that can process transactions.

## Systems
- `GolferSpawnSystem`: Handles periodic creation of NPC golfers.
- `GolferAISystem`: Manages golfer state transitions and target assignment.
- `EconomySystem`: Processes payments when a golfer is at a Pro-Shop.
- `SessionSystem`: Decrements usage timers and handles golfer departure.
