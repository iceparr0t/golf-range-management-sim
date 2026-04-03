# Track Specification: Centralize Game Balance Parameters

## Overview
This track aims to improve the maintainability and ease of balancing the simulation by extracting all hardcoded "magic numbers" that affect gameplay into `src/constants.py`. These parameters will be organized into logical groups (Economy, Turf, Golfer AI, World Setup) to allow for rapid iteration on game design without digging through system logic.

## Functional Requirements
### 1. Identify and Extract Gameplay Constants
- **Economy**: 
    - `BALL_BUCKET_PRICE` (currently $15)
    - `PREMIUM_ITEM_PRICE` (currently $50)
    - `WORKER_HIRING_COST` (currently $100)
- **Turf Simulation**:
    - `TURF_WEAR_RATE_GRASS` (currently 1)
    - `TURF_WEAR_RATE_MAT` (currently 1)
    - `MAINTENANCE_HEALTH_THRESHOLD` (currently 50)
- **Golfer AI**:
    - `GOLFER_SPAWN_INTERVAL` (currently 500)
    - `GOLFER_HITTING_DURATION` (currently hardcoded in UsageTimer logic)
- **Initial Setup**:
    - `INITIAL_TREASURY_BALANCE` (currently $1000)
    - `ENTRANCE_POS_X`, `ENTRANCE_POS_Y` (currently 0, ViewportHeight/2)

### 2. Standardized Naming & Grouping
- All balance constants must follow the `UPPER_SNAKE_CASE` naming convention.
- Constants must be grouped by system using comments in `src/constants.py`.

### 3. System Updates
- Update `src/main.py`, `src/systems/turf.py`, `src/systems/golfer_ai.py`, and any other relevant files to import and use the new constants.

## Acceptance Criteria
- [ ] No hardcoded gameplay balance numbers remain in system files or `main.py`.
- [ ] `src/constants.py` contains all gameplay parameters grouped logically.
- [ ] The simulation behavior remains identical to the current state after refactoring.
- [ ] All automated tests pass (after updating test expectations where necessary).

## Out of Scope
- Moving UI colors or glyphs (unless they are strictly gameplay-related).
- Implementing a dynamic balancing system (scaling costs over time).
- Creating separate config files (JSON/YAML).
