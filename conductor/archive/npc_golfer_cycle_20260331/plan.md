# Track 03 Implementation Plan: NPC Golfer Cycle & Basic Economy

## Phase 1: Economy & Spawning [checkpoint: 0e86050]
- [x] Task: Initialize Treasury (79cbc3d)
    - [ ] Add `Treasury` component to the `manager` entity in `main.py`.
- [x] Task: Implement Golfer Spawner (cf7e1fd)
    - [ ] Create `src/systems/golfer_ai.py` with a simple spawner that creates a "G" entity.
- [x] Task: Conductor - User Manual Verification 'Phase 1: Economy & Spawning' (Protocol in workflow.md) (0e86050)

## Phase 2: Pro-Shop & Payment [checkpoint: 2465744]
- [x] Task: Identify Service Points (2a2d2b0)
    - [ ] Update `init_world` or spawner to ensure `Pro-Shop` zones are findable by NPCs.
- [x] Task: Implement Payment Logic (66fe2a3)
    - [ ] Add logic to `GolferAISystem` to move to a Pro-Shop and increment the `Treasury`.
- [x] Task: Conductor - User Manual Verification 'Phase 2: Pro-Shop & Payment' (Protocol in workflow.md) (2465744)

## Phase 3: Hitting Loop & Departure [checkpoint: e51b965]
- [x] Task: Implement Hitting Session (6ead22a)
    - [ ] Add logic for golfers to find an empty `Hitting Bay` after paying and stay there for N ticks.
- [x] Task: Departure Logic (6ead22a)
    - [ ] Once the session is complete, move the golfer to the map edge and destroy the entity.
- [x] Task: Conductor - User Manual Verification 'Phase 3: Hitting Loop & Departure' (Protocol in workflow.md) (e51b965)

## Phase: Review Fixes
- [x] Task: Apply review suggestions (67d0489)
