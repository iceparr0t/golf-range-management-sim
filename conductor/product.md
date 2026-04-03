# Initial Concept
A golf range management simulation game. In the style of Dwarf Fortress or Songs of Syx, the game loop should be based on setting tasks for workers to complete, while NPC golfers come in to and pay to use the facility functions.

# Product Definition: Golf Range Management Sim

## Core Pillars
1. **Complex Agent Simulation**: Individual NPC workers and golfers have deep needs, schedules, and skills.
2. **Economic Mastery**: Success depends on balancing facility upgrades, staff costs, and customer revenue.
3. **Sim-Style Facility Management**: Building and organizing a golf range in a tile-based world, managing resources and worker tasks.

## Target Audience
- **Simulation Fans**: Players who enjoy deep, systemic games like *Dwarf Fortress* or *Songs of Syx*.
- **Tycoon Enthusiasts**: Fans of management games who love optimizing profit and growth.
- **Golf Fans**: Users who want to see a detailed simulation of the business side of golf.

## Key Features (Initial Release)
- **Zoning & Construction**: Designate functional areas (Hitting Bays, Pro-Shop, Driving Range) in a tile-based environment.
- **Worker Task Management**: Assign or prioritize tasks for staff AI (ball collection, maintenance, shop tending).
- **NPC Visitor Loop**: Dynamic arrival of golfers who pay for balls, use bays, and interact with the facility's economy.
- **2D Pixel Art Aesthetic**: A clean, isometric or top-down 2D view inspired by modern colony sims.
- **Staff Recruitment**: Actively hire new groundskeepers and shop staff to scale operations.

## Long-Term Goals
- **18-Hole Course Management**: Expansion into building and managing a full-scale 18-hole golf course that NPC golfers can play and rate based on their experience.
- **Seasonal Tournaments**: Events that bring in massive crowds and test facility capacity.
- **Weather Simulation**: Wind and rain affecting ball flight and customer behavior.
- **Custom Equipment Shop**: A deep crafting or inventory system for pro-shop sales.

# Product Requirements: Golf Range Management Sim

## Functional Requirements
### 1. Worker AI (ECS-Driven)
- **Simple Delivery Loop**: Workers should be able to move to a ball dispenser, pick up a bucket, and deliver it to an available hitting bay.
- **Priority-Based Decision Making**: Workers will prioritize tasks (e.g., ball collection vs. equipment repair) based on a simple priority system.
- **Facility Maintenance**: Workers perform specialized farming tasks (seeding, watering, mowing) and staff Pro Shop counters.
- **Survival & Fatigue Needs**: Workers will have fatigue levels and will seek rest (e.g., at a breakroom) when their fatigue exceeds a certain threshold.

### 2. NPC Golfer Logic
- **Basic Session Cycle**: Golfers will arrive, pay a fee, receive a bucket of balls, use a bay for a set duration, and then leave.
- **Smart Selection & Positioning**: Golfers automatically choose the best available turf tile (highest health/lowest wear) within a zone and stand on an adjacent tile while hitting.
- **Secondary Needs**: Golfers will have thirst/hunger needs that may trigger a purchase at a pro-shop or vending machine after their session.

### 3. Construction & Zoning
- **Area-Based Designation**: Users can drag-and-drop to designate zones (e.g., "Hitting Bay", "Driving Range", "Maintenance Yard").
- **Structural Integrity**: Commercial zones like the Pro Shop require specific structural elements (walls, counters) to be operational.
- **Turf Variety**: Users can choose between **Synthetic Mats** (low maintenance, high wear) and **Natural Grass** (high maintenance, growth lifecycle) when zoning hitting areas.
- **Object Placement**: Individual items (e.g., ball washers, dispensers, benches) can be placed within designated zones.
- **Physical Labor Flow**: Construction is not instantaneous; workers must physically travel to a site and perform a "build" action to complete a project.

### 4. Economy & Management
- **Direct Variable Pricing**: Users can adjust the price of buckets and shop items to maximize profit or customer satisfaction.
- **Operating Costs**: Daily staff wages and maintenance fees will be deducted from a central treasury.
- **Progressive Upgrades**: Users can spend capital to upgrade equipment (e.g., faster ball washers, higher-capacity dispensers).

## Non-Functional Requirements
- **High Information Density**: The TCOD-based UI must present all critical simulation data (worker status, golfer needs, treasury) clearly and concisely.
- **Responsive Controls**: Full keyboard support for all management and construction actions to ensure efficient play.
- **Scalability**: The ECS architecture must support hundreds of individual agents (workers and golfers) without significant performance degradation.
- **Modular Balancing**: All gameplay parameters (costs, rates, durations) must be centralized in a dedicated constants configuration to allow for rapid tuning and iteration.
