# Phase B: Depth — Simulation Complexity

## Goal
Add deeper simulation mechanics: worker fatigue, golfer secondary needs, placeable objects, ball collection, and driving range zones.

## Approach
Incremental additions following the same patterns as Phase A. Each task is independently testable. TDD: write failing tests first, then implement.

---

## B1: Worker Fatigue
- Add `Fatigue` component to workers (0-100, starts at 0)
- Workers gain fatigue per tick while BUSY or MOVING; lose fatigue while IDLE at base
- When fatigue hits `FATIGUE_THRESHOLD` (default 80), worker state changes to NEEDS_REST
- Add `ZoneType.BREAKROOM` — workers path to breakroom tiles when NEEDS_REST
- Add `FATIGUE_RECOVERY_RATE`, `FATIGUE_GAIN_RATE`, `FATIGUE_THRESHOLD` constants
- TaskAssignmentSystem skips NEEDS_REST workers for building/counter tasks
- Sidebar shows worker fatigue in selection details

## B2: Golfer Secondary Needs
- Add `GolferNeeds` component (thirst: 0-100, starts random 30-70)
- After hitting session, golfers check thirst level
- If thirst > 50 and operational pro-shop exists, golfer moves to counter for premium purchase
- Premium purchase reduces thirst; adds to treasury at premium price
- Golfers without needs just leave
- Logging: "Golfer purchased a premium item for $X."

## B3: Placeable Objects
- Add `PlaceableType` enum: BALL_DISPENSER, BALL_WASHER, BENCH
- Add `Placeable` component (type, operational: bool)
- New build mode keybind: `B` cycles through placeable types
- Placeables rendered as distinct characters ( dispenser='D', washer='W', bench='b')
- Placeables increase golfer satisfaction when present in zones
- Placeables require worker construction (BuildingSite)

## B4: Ball Collection
- Add `BallPile` component (count: int) assigned to hitting bays
- Each tick a golfer hits, bay gains balls in pile
- Workers with no building tasks auto-collect from piles and restock dispensers
- Visual indicator for pile size at bay

## B5: Driving Range Zone
- Add `ZoneType.DRIVING_RANGE` with longer range rendering
- Driving range tiles have distance markers
- Higher revenue per session than hitting bays
- Already defined in ZoneType enum — just needs implementation

## Affected Files
- `src/components/core.py` — Fatigue, FatigueThreshold, GolferNeeds, Placeable, BallPile
- `src/constants.py` — new constants
- `src/main.py` — new systems, new keybinds
- `src/systems/rendering.py` — new UI displays
- `src/systems/` — new: fatigue.py, golfer_needs.py, placeables.py, ball_collection.py
- `tests/` — corresponding test files

---

## Status

### Completed (Phase B)
All five Phase B items were implemented and verified:

- **B1: Worker Fatigue** ✅ — fatigue system with `Fatigue` component, `NEEDS_REST` state, and sidebar display
- **B2: Golfer Secondary Needs** ✅ — thirst system, `SECONDARY_PURCHASE` state, premium purchases (critical bug fixed during stabilization)
- **B3: Placeable Objects** ✅ — 3 types (dispenser/washer/bench), build mode cycling, satisfaction bonus
- **B4: Ball Collection** ✅ — `BallPile` component, accumulation per hit, worker auto-collection logic
- **B5: Driving Range Zone** ✅ — zone type with higher pricing, longer sessions (session duration bug fixed during stabilization)

### Deferred to Future Phases
- **Breakroom zone type** (`ZoneType.BREAKROOM`) — workers currently rest at hardcoded BASE_POS (40,25) instead of pathing to breakroom tiles
- **Driving range distance markers** — planned in B5 but not implemented
- **Passive turf degradation/growth** — `TurfSystem._handle_growth()` is a documented stub
- **Active placeable logic** — `PlaceableSystem.update()` is a documented stub (dispenser refill, washer decay)

### Stabilization Reference
The stabilization pass resolved critical bugs across all five Phase B systems. See the stabilization plan at `conductor/plans/phase-b-stabilization.md` and the fix commit `5a1ba30`.

[checkpoint: 43d17b5]
