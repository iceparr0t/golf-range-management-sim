# Phase B Stabilization Pass

## Goal
Fix critical bugs in the Phase B codebase, verify the test suite, and commit all uncommitted Phase B work to stabilize the project before moving on to remaining Phase B features.

## Approach
Fix bugs in order of severity (blockers first, then medium, then low/cosmetic), then run the full test suite, then stage and commit all Phase B code. Each bug fix is independently verifiable via existing and new tests.

---

## S1: Fix Golfer Needs Counter Query (Blocker)
- **Bug**: In `golfer_needs.py:54-62`, the query filters counters `.none_of(tags=["assigned"])` but then requires `"staffed" in counter.tags`. A counter only gets `"staffed"` when a worker is assigned to it, so no counter can ever satisfy both conditions. Golfers can never make secondary purchases.
- **Fix**: Change the query to `.none_of(tags=["assigned"])` → remove the `"staffed"` check, OR change to not exclude assigned counters and rely on the staffed check.
- **Affected**: `src/systems/golfer_needs.py`

## S2: Fix Driving Range Session Duration (Medium)
- **Bug**: `SessionSystem` in `golfer_ai.py` always uses `constants.GOLFER_HITTING_DURATION` (150) regardless of zone type. `DRIVING_RANGE_DURATION` (200) is defined in constants but never used.
- **Fix**: Have `SessionSystem` check the bay's zone type to use the correct duration.
- **Affected**: `src/systems/golfer_ai.py`

## S3: Fix Sidebar Selection Panel Overlap (Cosmetic)
- **Bug**: In `rendering.py`, the selection detail panel starts at `y_start = 7` which overlaps with build mode info displayed at earlier lines. The "--- Selection ---" header draws over existing sidebar content.
- **Fix**: Offset the selection detail panel start position below the build mode info.
- **Affected**: `src/systems/rendering.py`

## S4: Clean Up Unused SelectionEnd Component (Low)
- The `SelectionEnd` dataclass is defined in `core.py:120` but never referenced anywhere in the codebase. Only `SelectionStart` is used.
- **Fix**: Remove it or add a comment noting it's reserved for future use.
- **Affected**: `src/components/core.py`

## S5: Document Deferred Stubs (Low)
- `PlaceableSystem.update()` is a stub (`pass` in `placeables.py:17`)
- `TurfSystem._handle_growth()` is a stub (deferred passive growth in `turf.py:83`)
- Add comments marking these as explicitly deferred with reasoning.

## S6: Test Suite Verification
- Run `PYTHONPATH=. ./venv/bin/python3 -m pytest tests/ -v` from the project root
- Fix any test failures (max 2 fix attempts per failure)

## S7: Commit Phase B Code
- Stage all Phase B source and test files
- Commit with proper conventional commit messages

## Risks
- Test suite may have regressions from Phase B changes — need to fix any before committing
- Save/load with pickle may not survive component changes
- Some Phase B tasks (breakroom, distance markers) are explicitly deferred
