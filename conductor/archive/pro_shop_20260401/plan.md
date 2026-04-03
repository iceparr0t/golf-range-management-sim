# Track Implementation Plan: Pro Shop Construction & Systems

## Phase 1: Structural Validation & Counter Object [checkpoint: 825c394]
- [x] Task: Implement 'Counter' Component & Entity Template (d6a1109)
    - [ ] Define `Counter` component in `src/components/core.py`.
    - [ ] Update `main.py` to allow building Counters (similar to how bays are built).
- [x] Task: Pro Shop Validation System (d6a1109)
    - [ ] Create `src/systems/validation.py` to check for enclosure (walls) and counter presence in Pro Shop zones.
    - [ ] Add `Operational` tag to valid shops.
- [x] Task: Conductor - User Manual Verification 'Phase 1: Structural Validation & Counter Object' (Protocol in workflow.md) (00dc274, e8ab932)

## Phase 2: Staffing & Counter Duty [checkpoint: cd17d23]
- [x] Task: Implement 'CounterDuty' Task & AI (5b77f5f)
    - [ ] Define `CounterDuty` task in `src/components/core.py`.
    - [ ] Update `TaskAssignmentSystem` to handle assigning idle workers to counters.
- [x] Task: Counter-Worker Linkage (5b77f5f)
    - [ ] Implement relation logic to track which worker is at which counter.
    - [ ] Update `Operational` status to include a `Staffed` tag if a worker is present.
- [x] Task: Conductor - User Manual Verification 'Phase 2: Staffing & Counter Duty' (Protocol in workflow.md) (dbc9f8d)

## Phase 3: Transaction Logic & Categorization [checkpoint: e47df16]
- [x] Task: Update Economy System for Premium Items (20c7a76)
    - [ ] Modify `EconomySystem` to distinguish between `BALLS` and `PREMIUM` transactions.
    - [ ] Implement staff check for `PREMIUM` sales.
- [x] Task: Thematic Message Logging (20c7a76)
    - [ ] Update `LoggingSystem` or transaction logic to use golf-thematic lexicon.
- [x] Task: Conductor - User Manual Verification 'Phase 3: Transaction Logic & Categorization' (Protocol in workflow.md) (20c7a76)

## Phase 4: Recruitment (Hiring) System [checkpoint: 43941b5]
- [x] Task: UI Integration for Hiring (4ae0513)
    - [ ] Add "Hire Staff (H)" hotkey/indicator to the Sidebar.
- [x] Task: Worker Spawning & Economic Cost (5d6ee5a)
    - [ ] Implement `RecruitmentSystem` to deduct funds and spawn a new `Worker` at the map entrance.
- [x] Task: Conductor - User Manual Verification 'Phase 4: Recruitment (Hiring) System' (Protocol in workflow.md) (70b5ed2)

## Phase 5: Visual Feedback & Indicators [checkpoint: 0be1309]
- [x] Task: Floating Currency Indicators (e2bc369)
    - [ ] Implement a system for short-lived floating glyphs ("+") above transaction sites.
- [x] Task: Conductor - User Manual Verification 'Phase 5: Visual Feedback & Indicators' (Protocol in workflow.md) (23f03fb)

## Phase: Review Fixes
- [x] Task: Apply review suggestions (28db7e6)
