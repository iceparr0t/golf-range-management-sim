# Implementation Plan - Track 01: Scaffolding & Core Loop

## 1. Project Initialization
- [ ] Run `npm create vite@latest . -- --template react-ts --yes`
- [ ] Run `npm install`
- [ ] Setup folder structure: `src/components`, `src/hooks`, `src/styles`.

## 2. Core State Hook
- [ ] Create `src/hooks/useGameState.ts`:
    - Define `GameState` interface.
    - Implement `tick` logic for time progression.
    - Implement `sellBucket`, `collectBalls`, `startDay`, `endDay` actions.

## 3. UI Implementation
- [ ] `App.tsx`: Layout with header (time/wallet), main view (actions), and footer (stats).
- [ ] `Dashboard.tsx`: Action buttons for selling buckets and collecting balls.
- [ ] `SummaryModal.tsx`: Overlay to show end-of-day stats.

## 4. Basic Styling
- [ ] `src/styles/App.css`: Professional, clean UI with a "green" golf theme.

## 5. Verification
- [ ] Run `npm run dev` and verify:
    - Time advances when "Start Day" is clicked.
    - Wallet increases when "Sell Bucket" is clicked.
    - Inventory decreases correctly.
    - "End Day" summarizes the session.
