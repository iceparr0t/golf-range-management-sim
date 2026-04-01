# Track 02 Implementation Plan: Zoning & Basic Construction

## Phase 1: Zone Data & Input [checkpoint: 9fa0799]
- [x] Task: Define Zone & BuildingSite Components (4cc6613)
    - [ ] Update `src/components/core.py` with `ZoneType`, `Zone`, and `BuildingSite` components.
- [x] Task: Basic Cursor Input (7f8cbb0)
    - [ ] Implement a `Cursor` entity and a simple input handler in `main.py` to move it.
- [x] Task: Rectangular Selection Logic (68053a4)
    - [ ] Implement the ability to set a "start" and "end" point for a rectangle and visualize it.
- [x] Task: Conductor - User Manual Verification 'Phase 1: Zone Data & Input' (Protocol in workflow.md) (9fa0799)

## Phase 2: Construction Logic [checkpoint: 8753201]
- [x] Task: Implement Construction System (a4d6276)
    - [ ] Create `src/systems/construction.py` to increment progress on `BuildingSite` entities.
- [x] Task: Task Spawner for Zones (e122495)
    - [ ] Create a system that converts a finished "Selection" into a `BuildingSite` entity with a `Task` attached.
- [x] Task: Conductor - User Manual Verification 'Phase 2: Construction Logic' (Protocol in workflow.md) (8753201)

## Phase 3: Visual Feedback & Integration [checkpoint: ffc4dea]
- [x] Task: Update Rendering for Sites (563349c)
    - [ ] Update `RenderingSystem` to show building progress (e.g., different characters or colors based on %).
- [x] Task: Full Loop Verification (e122495)
- [x] Task: Refine worker positioning for visibility (9631938)
    - [x] Update `Task` component with `reach`.
    - [x] Update `MovementSystem` to respect `reach`.
    - [x] Update `ConstructionSystem` to work with adjacent workers.
- [x] Task: Conductor - User Manual Verification 'Phase 3: Visual Feedback & Integration' (Protocol in workflow.md) (ffc4dea)

## Phase: Review Fixes
- [x] Task: Apply review suggestions (738e359)
