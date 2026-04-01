# Track 02 Specification: Zoning & Basic Construction

## Goal
Implement the ability for players to designate rectangular areas as "Zones" and have staff workers automatically move to these areas to perform construction work.

## Scope
- **Zoning Data**: Define components for `Zone` (type, bounds) and `BuildingSite` (progress, cost).
- **Player Input**: Implement a cursor-based "selection" mode to drag-and-drop rectangular zones.
- **Construction System**: A system that detects unfinished `BuildingSite` entities and assigns them as `Tasks` to idle workers.
- **Task Progression**: Workers perform a "build" action while at a site, increasing progress until completion.

## Components
- `Zone`: Type (e.g., "HITTING_BAY", "PRO_SHOP") and its bounding box.
- `BuildingSite`: Current progress (int) and target effort (int).
- `Workable`: A tag or component indicating an entity requires worker intervention.

## Systems
- `InputSystem`: Handles keyboard/mouse to define zone boundaries.
- `ConstructionSystem`: Updates `BuildingSite` progress when a worker with a matching task is at the same position.
- `TaskAssignmentSystem`: (Refinement) Finds unassigned `BuildingSite` entities and assigns them to IDLE workers.
