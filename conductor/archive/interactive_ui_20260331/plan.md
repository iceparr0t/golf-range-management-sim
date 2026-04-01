# Track 04 Implementation Plan: Interactive UI & HUD

## Phase 1: Layout & Sub-Consoles [checkpoint: e17526d]
- [x] Task: Define Layout Constants (2155d6e)
    - [ ] Add constants for panel sizes and positions in `src/main.py`.
- [x] Task: Implement Sub-Console Rendering (6e3fa0b)
    - [ ] Refactor `src/systems/rendering.py` to draw to a viewport console instead of root.
    - [ ] Create a `UIRenderingSystem` to draw the Sidebar and Footer frames.
- [x] Task: Conductor - User Manual Verification 'Phase 1: Layout & Sub-Consoles' (Protocol in workflow.md) (e17526d)

## Phase 2: Status Panel & Messaging [checkpoint: b97e43b]
- [x] Task: Implement Message Log (74e9375)
    - [ ] Create a system to store and display the last N events in the Footer.
- [x] Task: Display Global Stats (5e0fc06)
    - [ ] Move Treasury and Tick displays into the Sidebar panel with proper formatting.
- [x] Task: Conductor - User Manual Verification 'Phase 2: Status Panel & Messaging' (Protocol in workflow.md) (b97e43b)

## Phase 3: Selection & Detail View [checkpoint: 0499a83]
- [x] Task: Cursor-Entity Interaction (c06c868)
    - [ ] Implement logic to detect which entity is at the cursor position.
- [x] Task: Implement Detail Panel (377b4d1)
    - [ ] Display specific data (e.g., Worker State, Building %) in the Sidebar when an entity is highlighted.
- [x] Task: Conductor - User Manual Verification 'Phase 3: Selection & Detail View' (Protocol in workflow.md) (0499a83)
kflow.md)
