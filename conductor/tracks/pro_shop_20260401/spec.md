# Track Specification: Pro Shop Construction & Systems (v2)

## Overview
This track implements the Pro Shop as a multi-tier commercial hub. It enforces structural requirements (enclosure/counters) and introduces a staffing dependency for premium items. Additionally, it adds a global management action to hire new staff members.

## Functional Requirements
### 1. Structural & Equipment Requirements
- **Validation**: A Pro Shop requires **Walls** and at least one **Counter** to be valid.
- **Construction**: Workers must physically build walls and counters within the Pro Shop zone.

### 2. Transaction Categorization & Staffing
- **Automated Sales**: Golfers can pay for **Ball Buckets** automatically at any operational Pro Shop (no staff required).
- **Staffed Sales**: Premium items (Attire, Food, Beverages - to be added/extended) **require** a worker at a counter to process. 
- **Staff Duty**: Implementation of a "Counter Duty" task for workers.

### 3. Recruitment System (Hiring)
- **Hiring Action**: A button or hotkey in the UI/Management screen to "Hire Staff".
- **Economic Cost**: Hiring staff has an upfront cost (from Treasury) and increases recurring wage expenses.
- **Spawn Logic**: New workers spawn at the map edge or entrance upon hiring.

### 4. Economic Visuals & Logs
- **Floating Cash Indicators**: "+" glyphs appear during transactions.
- **Message Log**: Log specific golf-thematic messages for both automated and staffed sales.

## Acceptance Criteria
- [ ] Pro Shop zone requires walls and counters to process any payments.
- [ ] Ball bucket sales proceed automatically if structural requirements are met.
- [ ] Premium item slots (preliminary implementation) check for staff presence.
- [ ] A "Hire Worker" command correctly deducts funds and spawns a new staff entity.
- [ ] The TCOD UI provides feedback for the hiring process and individual transactions.

## Out of Scope
- Detailed menu for selecting specific food/attire types (generic categories for now).
- Training system for staff skills.
- Staff firing or retirement.
