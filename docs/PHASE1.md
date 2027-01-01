# Phase 1 — Windows acceptance checklist

## Installation
Install Python 3.10+ with Tkinter using the standard Windows installer.
Double-click `Run_Windows.bat` and choose an installed browser in the main panel. No browser driver or pip install is required.

## Offline tests
Run from the repository root:

    python -m unittest discover -s tests -v
    python -m compileall -q app.py classroom.py classroom_ui.py

Tests cover class limits, duplicate class labels, independent statuses, queue ordering, persistence, corrupt-state handling, atomic save failures, schema validation, and CSV export. Browser launch tests mock external calls.

## Manual Windows GUI checks
- Open the dashboard from the main window; open again and confirm it focuses the existing dashboard rather than opening another.
- Create two classes with different participant counts. Switch classes and confirm the roster, counts, and progress bar are independent.
- Select a participant, request a username suggestion, and copy it; switching participant clears the suggestion.
- Record a ready participant and a blocked participant; confirm the launch button is disabled for the blocked row.
- Select next pending participant; confirm it does not open a browser.
- Close and reopen the dashboard; confirm status persists. Export CSV and verify the exported columns.
- Verify the Phase 0 checkpoints and browser selector still work.
