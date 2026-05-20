# Phase C: Polish & Quality of Life

## Goal
Add gameplay polish features: breakroom zone, driving range distance markers, pause/speed controls, bankruptcy handling, and UI refinements.

## Approach
Incremental additions following established ECS patterns. Each task independently testable.

---

## C1: Breakroom Zone
- Add `ZoneType.BREAKROOM` to the ZoneType enum (already exists as `MAINTENANCE`, needs rename or addition)
- Workers path to breakroom tiles when `NEEDS_REST` instead of hardcoded BASE_POS
- Breakroom tiles provide fatigue recovery bonus
- Visual distinction in rendering

## C2: Driving Range Distance Markers
- Add distance marker labels to driving range zone tiles
- Markers increment with distance from hitting position
- Visual rendering of yardage numbers

## C3: Pause & Speed Controls
- `Space` key toggles simulation pause
- `>` key increases tick speed (faster auto-ticks)
- `<` key decreases tick speed
- Visual pause indicator in sidebar

## C4: Treasury Bankruptcy Handling
- When treasury balance goes below a threshold, trigger game over
- Display game over screen with stats summary
- Allow restart from game over screen

## C5: Turf Passive Growth
- Implement `TurfSystem._handle_growth()` — currently a stub
- Grass slowly degrades without maintenance
- Visual indicators for degrading turf

## C6: Headless Mode Enhancements
- Add `--output <file>` flag to write headless results to a file
- Add metrics collection (tick count, golfers served, revenue)
- Better summary output format

## Affected Files
- `src/components/core.py` — Breakroom zone type, game over state
- `src/constants.py` — new constants
- `src/main.py` — pause/speed controls, game over handling
- `src/systems/rendering.py` — breakroom visuals, distance markers, game over screen
- `src/systems/fatigue.py` — breakroom pathfinding
- `src/systems/turf.py` — passive growth implementation

## Risks
- Breakroom pathfinding adds complexity to worker AI
- Game over may frustrate if triggered too early — needs careful threshold tuning
- Speed controls may cause visual artifacts if tick rate exceeds render rate

---

## Status

### Completed (Phase C)
- **C1: Breakroom Zone** ✅ — ZoneType.BREAKROOM, worker pathfinding to breakroom tiles, recovery bonus, 'B' rendering
- **C2: Driving Range Distance Markers** ✅ — numeric yardage display replacing uniform 'R' character
- **C3: Pause & Speed Controls** ✅ — Space toggle, >/< speed adjust (0.5x-5.0x), sidebar indicator
- **C4: Treasury Bankruptcy Handling** ✅ — BANKRUPTCY_THRESHOLD, GameOver component, stats screen, R to restart
- **C5: Turf Passive Growth** ✅ — natural SPROUT→MATURE growth, MATURE→DIRT degradation, MAT passive wear
- **C6: Headless Mode Enhancements** ✅ — --output flag, peak metrics, formatted summary

All 118 tests pass.

[checkpoint: a749316]
