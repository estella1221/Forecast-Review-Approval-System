# Acceptance tests — not yet run in Microsoft 365

Record actual result and date after deployment; do not mark a test passed without observing it.

| ID | Procedure | Expected | Result |
|---|---|---|---|
| T01 | Import forecasts.csv | 18 records, unique forecast keys | Not run |
| T02 | Search Grocery | Three Grocery records, including multiple forecast versions | Not run |
| T03 | Submit 1320 units for F001 with reason | New Pending adjustment linked to F001 | Not run |
| T04 | Submit with empty reason | Validation error, no new record | Not run |
| T05 | Enter -5, 1.5, letters or blank | Validation error; no new record | Not run |
| T06 | Submit another adjustment for same F001 | Duplicate blocked or unique constraint error | Not run |
| T07 | Approve the test adjustment | Status Approved, reviewer and date saved; F001 remains 1200 | Not run |
| T08 | Submit adjustment for F002 then reject with reason | Status Rejected; F002 original units unchanged | Not run |
| T09 | Refresh app / reopen SharePoint | Saved decisions still present | Not run |
| T10 | Compare F007 and F013 | Same product and target, separate snapshots | Not run |
| T11 | Simulate append of new forecast version with unique key | Prior rows and adjustment remain unchanged | Not run |
| T12 | Try saving without connection | Error shown, no false success | Not run |
