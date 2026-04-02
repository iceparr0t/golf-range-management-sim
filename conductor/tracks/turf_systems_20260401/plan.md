# Track 05 Implementation Plan: Turf Systems and Hitting Zones

## Phase 1: Turf Component & Lifecycle [checkpoint: c484c71]
- [x] Task: Define Turf Component & States (803423a)
    - [ ] Create `TurfType` and `TurfState` enums in `src/components/core.py`.
    - [ ] Add `Turf` component with `type`, `state`, `health`, `wear`, and `last_tick`.
- [x] Task: Implement Turf Lifecycle Logic (c9e7a19)
    - [ ] Create `src/systems/turf.py` to handle growth transitions (DIRT -> SPROUT -> MATURE) based on ticks and maintenance.
    - [ ] Implement wear accumulation for both Grass and Mats when a session is active.
- [x] Task: Conductor - User Manual Verification 'Phase 1: Turf Component & Lifecycle' (Protocol in workflow.md) (c484c71)

## Phase 2: Maintenance & Task Spawning [checkpoint: 1e1b728]
- [x] Task: Implement Turf Task Generator (1f05742)
    - [ ] Add logic to `src/systems/turf.py` to spawn `Seeding`, `Watering`, `Mowing`, and `Mat Replacement` tasks.
    - [ ] Ensure tasks are only spawned when thresholds (e.g., < 20% health, 100% wear) are met.
- [x] Task: Worker Maintenance Interaction (1cca74d)
    - [ ] Update `src/systems/task_assignment.py` (or relevant system) to handle these new task types.
    - [ ] Ensure workers "repair" or "advance" the turf state upon completion.
- [x] Task: Conductor - User Manual Verification 'Phase 2: Maintenance & Task Spawning' (Protocol in workflow.md) (1e1b728)

## Phase 3: Golfer Interaction: Selection & Positioning [checkpoint: 6cca1e9]
- [x] Task: Refine Golfer Hitting Tile Selection (dc118ec)
    - [ ] Update `src/systems/golfer_ai.py` to filter hitting tiles in a zone by `health` and `wear` (choosing the "best" one).
- [x] Task: Implement Adjacent Hitting Position (845f93f)
    - [ ] Update golfer AI to move to an **adjacent** tile of the chosen hitting target.
    - [ ] Ensure the "Hitting" state targets the adjacent tile correctly.
- [x] Task: Conductor - User Manual Verification 'Phase 3: Golfer Interaction: Selection & Positioning' (Protocol in workflow.md) (6cca1e9)

## Phase 4: Visuals & Detail View [checkpoint: 3110f22]
- [x] Task: Update Rendering System for Turf (4fc5d8d)
    - [ ] Add glyphs ('.', ',', '"', '#') and colors for different turf types and growth stages in `src/systems/rendering.py`.
- [x] Task: Detail Panel: Turf Info (cea94a8)
    - [ ] Update the sidebar to display turf state, health, and wear when the cursor is over a turf tile.
- [x] Task: Conductor - User Manual Verification 'Phase 4: Visuals & Detail View' (Protocol in workflow.md) (cea94a8)

## Phase: Review Fixes
- [x] Task: Apply review suggestions (6eb6708)
