# Microsoft 365 setup

## 0. Access
Sign in to https://lists.microsoft.com/ and https://make.powerapps.com/ using an eligible work/school account. Create only on a permitted sandbox/test SharePoint site with no sensitive data. Both lists must be on the same site for the lookup. Do not use a shared team production site.

## 1. Forecasts
In Lists select New list > From CSV, select forecasts.csv, set types as follows, name the list Forecasts, and save to the permitted SharePoint site (not a personal list if the lookup is unavailable). If the importer creates unexpected display names, correct them or create the columns manually and paste data in grid view. Use exact names without spaces.

| Column | Type | Rule |
|---|---|---|
| Title | Single line text | Required; unique; forecast key |
| Product | Single line text | Required |
| TargetMonth | Date only | Required |
| ForecastVersion | Single line text | Required; YYYY-MM |
| Model | Single line text | Required |
| OriginalUnits | Number | Required; minimum 0; zero decimals |

Confirm 18 rows and unique Titles. F007 and F013 represent different versions for Household demand in February 2027. Enable list version history if available. No edits to historical rows in the app.

## 2. ForecastAdjustments
New list > Blank list, name ForecastAdjustments, same site.

| Column | Type | Rule |
|---|---|---|
| Title | Single line text | Required; unique when supported (same forecast key for one adjustment per snapshot) |
| Forecast | Lookup | Forecasts list, Title column; single value, required |
| AdjustedUnits | Number | Required, min 0, zero decimals |
| Reason | Multiple lines of text | Required, plain text |
| Status | Choice | Pending, Approved, Rejected; default Pending |
| ReviewedBy | Single line text | Optional |
| ReviewedAt | Date and time | Optional |
| ReviewerComment | Multiple lines of text | Optional, plain text |

SharePoint supplies Created, Created By, Modified and Modified By automatically. Enable version history for this list. Make two views: Pending Review (Status=Pending) and Decision History (Status is Approved or Rejected). Use synthetic records only.

## 3. Power Apps
At make.powerapps.com, select the permitted environment. Create a blank canvas app (tablet layout); name it Forecast Review and Approval. Add data > SharePoint, select the test site's URL and both lists. If your environment requires a generated app, start from Forecasts then add ForecastAdjustments as a second data source; rename or replace generated controls according to the formulas.

Use classic controls for the starter formulas: vertical galleries, text inputs, buttons and labels. Create three screens (scrForecasts, scrAdjust, scrReview). See POWER_FX.md for names/properties. Add labels explaining units and status. Use the preview play button to test. Save privately; publish only if permitted.

## 4. Evidence for portfolio
Capture: Forecasts list showing versions, adjustment list with review status, app browsing screen, submitting adjustment, and approval screen. Remove account names/site URLs from public screenshots. Export app if the tenant permits. Record each acceptance test as pass/fail and the date. Do not claim completed integration until read/write tests pass.

## 5. Monthly refresh design
Append new forecast rows with new unique Titles and a new ForecastVersion; never overwrite previous rows. Proposed later improvement: deterministic business key, validation against duplicates before import, immutable source permissions, and export of original/adjusted/approved values. Version history helps inspection but is not tamper-proof.
