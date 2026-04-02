# Track Specification: Turf Systems and Hitting Zones (v2)

## Overview
This track introduces a dynamic "Turf" system with a focus on a realistic lifecycle for natural grass and improved NPC golfer interactions. It includes a "farming" loop for grass (Seeding -> Growing -> Maintenance) and refined golfer positioning and selection logic.

## Functional Requirements
### 1. Turf Lifecycle & Types
- **Natural Grass (The "Farming" Loop)**:
    - **States**: `DIRT/SEED` -> `SPROUT` -> `MATURE` (Usable).
    - **Construction**: Creating a grass zone spawns a **"Seeding"** task for workers.
    - **Growth**: Growth requires **"Watering"** and **"Mowing"**. Condition increases over time if these tasks are met.
    - **Usage**: Only `MATURE` grass can be used by golfers. Each session reduces the "Health" (Wear).
- **Synthetic Mats**:
    - **State**: Always `USABLE` (no growth period).
    - **Usage**: Each session increases "Wear".
    - **Maintenance**: Requires **"Mat Replacement"** when wear reaches 100%.

### 2. NPC Golfer Interactions
- **Selection Logic**: When a golfer is assigned a hitting zone, they will choose the tile within that zone with the **highest health / lowest wear**.
- **Positioning**: Golfers will stand on an **adjacent** tile when hitting, rather than on the hitting tile itself. The hitting tile is the "Target" of their action.

### 3. Maintenance & Tasks
- **Automatic Task Spawning**:
    - **Watering/Mowing**: Triggered based on growth/health thresholds for grass.
    - **Mat Replacement**: Triggered when a mat is worn out.
- **Worker AI**: Workers must navigate to the tile and perform the relevant "Farm/Maintenance" action.

### 4. Visual Representation
- **Growth Stages**:
    - `DIRT/SEED`: `.` (Brown)
    - `SPROUT`: `,` (Light Green)
    - `MATURE`: `"` (Dark Green)
- **Synthetic Mats**: `#` (Gray/Charcoal)

## Acceptance Criteria
- [ ] Users can designate "Grass" or "Mat" hitting zones.
- [ ] Grass zones require seeding, watering, and mowing before becoming usable.
- [ ] Golfers correctly choose the "best" tile in a zone for their session.
- [ ] Golfers stand adjacent to the hitting tile while in the "Hitting" state.
- [ ] Natural grass health degrades with use and requires ongoing care.
- [ ] TCOD console visually represents all turf types and growth stages.

## Out of Scope
- Fertilizer/Chemical simulation.
- Impact of weather (rain/sun) on growth (manual watering/mowing only for now).
- Different grass species.
