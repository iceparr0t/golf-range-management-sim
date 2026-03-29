# Tech Stack

## Language & Core
- **Language:** Python 3.11+
- **Game Library:** `tcod`
- **ECS Library:** `tcod-ecs` (Entity Component System)

## Focus: Deep Simulation
- **Architecture:** ECS-driven for performance and scalability (support for 5,000+ active NPCs).
- **Data Schema First:** Focus on components (Position, Name, Task) and systems before graphics.
- **Pathfinding:** Built-in `tcod` A* pathfinding.
- **Field of View:** Built-in `tcod` FOV (Field of View).

## Antigravity Synergy
- **Structured Data:** ECS allows the Antigravity agent to reason through "Hunger" components and "Metabolism" systems without complex class inheritance.
- **Scaling:** Data-oriented design allows for highly efficient processing of NPC behaviors.

## Development Tools
- **Environment:** Poetry or venv
- **Linting:** Ruff
- **Build System:** N/A (Python script entry point)
- **Asset Generation:** Nano Banana (AI-driven tile and sprite generation)
