# Track Implementation Plan: Centralize Game Balance Parameters

## Phase 1: Constants Definition & Initial Setup [checkpoint: 0091d19]
- [x] Task: Populate `src/constants.py` with balance groups (1a41e2e)
    - [ ] Create groups: Economy, Turf, Golfer AI, World Setup.
    - [ ] Define initial set of constants identified in spec.md.
- [x] Task: Refactor World Initialization (`src/main.py`) (1c87531)
    - [ ] Use `INITIAL_TREASURY_BALANCE`.
    - [ ] Use `ENTRANCE_POS_X` and `ENTRANCE_POS_Y`.
- [x] Task: Conductor - User Manual Verification 'Phase 1: Constants Definition & Initial Setup' (Protocol in workflow.md) (0091d19)

## Phase 2: Economy & Golfer AI Refactor [checkpoint: 7ddc662]
- [x] Task: Update `GolferSpawnSystem` (a5dd2e4)
    - [ ] Move `interval=500` to `GOLFER_SPAWN_INTERVAL`.
- [x] Task: Update `EconomySystem` (a5dd2e4)
    - [ ] Replace hardcoded $15 and $50 with `BALL_BUCKET_PRICE` and `PREMIUM_ITEM_PRICE`.
- [x] Task: Update Hiring Logic in `src/main.py` (a5dd2e4)
    - [ ] Replace hardcoded $100 with `WORKER_HIRING_COST`.
- [x] Task: Update tests to use constants (a5dd2e4)
    - [ ] Ensure `tests/test_economy.py` and `tests/test_golfer_ai.py` use constants for assertions.
- [x] Task: Conductor - User Manual Verification 'Phase 2: Economy & Golfer AI Refactor' (Protocol in workflow.md) (7ddc662)

## Phase 3: Turf Simulation Refactor [checkpoint: 659be4b]
- [x] Task: Update `TurfSystem` (cf65f85)
    - [ ] Replace hardcoded wear rates with `TURF_WEAR_RATE_GRASS` and `TURF_WEAR_RATE_MAT`.
- [x] Task: Standardize Thresholds (cf65f85)
    - [ ] Use `MAINTENANCE_HEALTH_THRESHOLD` for spawning mowing tasks.
- [x] Task: Update tests (cf65f85)
    - [ ] Ensure `tests/test_turf_system.py` uses constants for assertions.
- [x] Task: Conductor - User Manual Verification 'Phase 3: Turf Simulation Refactor' (Protocol in workflow.md) (659be4b)

## Phase 4: Final Validation & Documentation [checkpoint: 7cd6683]
- [x] Task: Audit codebase for remaining hardcoded numbers (77f89ca)
    - [ ] Search all systems for \"magic numbers\" and move to `constants.py` if appropriate.
- [x] Task: Final Test Run (77f89ca)
    - [ ] Execute all tests to ensure 100% pass rate and behavior preservation.
- [x] Task: Conductor - User Manual Verification 'Phase 4: Final Validation & Documentation' (Protocol in workflow.md) (7cd6683)
