# Phase 1 — Windows acceptance checklist

## Installation
Install Python 3.10+ with Tkinter using the standard Windows installer.
Check out the feature branch and double-click Run_Windows.bat. Choose a trusted
installed browser in the original PoC panel. No browser driver or pip install
is required.

## Offline tests
Run from the repository root:

    python -m unittest discover -s tests -v
    python -m compileall -q app.py classroom.py classroom_ui.py

Tests cover class limits, duplicate class labels, independent statuses, manual
queue ordering, persistence, corrupt-state handling, atomic save failures,
schema restrictions, and CSV export. Browser launch tests mock external calls.

## Manual Windows GUI checks
- Open the dashboard from the original window; open again and check that it
  focuses the existing dashboard rather than opening another.
- Create two classes with different participant counts. Switch classes and
  confirm the roster, counts and progress bar are independent.
- Select a participant, request a username suggestion and copy it; switching
  participant clears the suggestion. It is not stored or checked with Roblox.
- Record a ready participant only after user confirmation. Record a blocked
  participant and confirm the browser-launch button is disabled for that row.
- Select next pending participant; confirm it does not open a browser.
- Close and reopen the dashboard; confirm status persists. Export CSV and check
  it contains only class labels, anonymous participant numbers, status and
  manual-attestation source.
- Verify the original Phase 0 checkpoints and browser selector still work.
- For an authorized participant/guardian only, open the official registration
  page via explicit confirmation. Complete the form manually. Stop if blocked.

The dashboard is an administrative assistant, not an automated account
provisioning system. Do not store real names, birth dates, passwords, or contact
details in the class label. Do not share the local roster unnecessarily.
