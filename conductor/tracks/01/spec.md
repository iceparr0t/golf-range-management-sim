# Specification - Track 01: Scaffolding & Core Loop

## Objective
Establish the project structure and a functional "Daily Operation" loop.

## Functional Requirements
- **Project Setup:** Initialize a Vite project with React and TypeScript.
- **Game State:**
    - `currentTime`: Represents the in-game time (e.g., 8:00 AM to 8:00 PM).
    - `wallet`: Current cash on hand.
    - `inventory`: Number of clean balls available for buckets.
- **Mechanics:**
    - **Start Day:** Begins the time progression.
    - **Sell Bucket:** Decreases inventory, increases wallet.
    - **Collect Balls:** (Simplified) Increases inventory.
    - **End Day:** Summarizes daily earnings and resets for the next day.
- **UI:** Simple dashboard showing time, wallet, inventory, and action buttons.
