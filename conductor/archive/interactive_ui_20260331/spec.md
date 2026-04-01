# Track 04 Specification: Interactive UI & HUD

## Goal
Implement a structured multi-panel user interface using TCOD sub-consoles. This will separate the world view from management information, providing the player with better situational awareness.

## Scope
- **Sub-Console Layout**: Partition the TCOD window into functional areas:
    - **World View**: Primary area for the grid simulation.
    - **Sidebar (Status Panel)**: Display global stats (Treasury, Staff, Golfers).
    - **Footer (Message Log)**: Scrollable log for important simulation events.
- **Selection Detail**: A panel that appears when the cursor is over an entity, showing detailed ECS component data.
- **Event Logging**: A global system to push text messages to the footer.

## Components
- `MessageLog`: List of strings (Stored on the `manager` entity).
- `Selected`: Tag marking an entity currently being inspected.

## Systems
- `UIRenderingSystem`: Handles the creation and blitting of sub-consoles to the root console.
- `SelectionSystem`: Automatically tags the entity under the cursor as `Selected`.
- `LoggingSystem`: Helper to manage the message buffer.
