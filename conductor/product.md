# Golf Range Management Sim - Product Definition

## Vision
A deep, ECS-driven simulation where players manage a high-capacity golf range and academy. Inspired by the depth of **Dwarf Fortress** and the scale of **Songs of Syx**, the game focuses on emergent NPC behaviors, complex facility management, and task-based staff control.

## Core Pillars
- **Deep Simulation:** Powered by `tcod-ecs`, supporting thousands of NPCs with individual needs (Satisfaction, Energy) and routines.
- **Task-Based Management:** Players do not control staff directly but designate tasks (Building, Maintenance, Sales) which staff fulfill based on their AI and priorities.
- **ASCII/Tile Aesthetic:** A "premium terminal" look using `tcod` and Nano Banana generated assets.

## Gameplay Loop
1. **Design & Build:** Ghost-planning facilities (stalls, clubhouse, greens).
2. **Assign Tasks:** Staff (pros, maintenance, shop-keep) independently execute orders.
3. **Simulate & Observe:** Golfers arrive, use facilities, and provide data for optimization.
4. **Maintenance & Growth:** Manage deterioration, staff fatigue, and expanding the simulation's complexity.

## Key Sub-Systems
- **Turf Management:** Deep simulation of grass health and wear (from previous "Short Game" iterations).
- **Pro-Shop Economy:** Inventory management and service quality.
- **Coaching Academy:** NPC skill progression over long-term simulation.

## Long-Term Goals
1. **Goal 1: Deep Range & Academy Management.** Develop the core gameplay around constructing and operating a high-capacity golf range and academy. This must be fully realized before expanding.
2. **Goal 2: Full Course Management.** Once the range is stable, expand the simulation to include the management of a full 18-hole golf course in addition to the range.
