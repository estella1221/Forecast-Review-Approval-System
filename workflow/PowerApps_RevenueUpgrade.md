# Revenue review app extension (implementation guide)
The original prototype uses **synthetic units** on its original Forecasts and ForecastAdjustments lists. Keep that working app. RevenueForecasts is a separate financial dataset with USD millions. Do not mix units or repurpose existing records.
Create a separate canvas app or duplicate the existing app, connect RevenueForecasts and the proposed RevenueAdjustments list. Add a gallery ordered by TargetMonth; show TargetMonth, ForecastVersion, OriginalRevenueUSDMillions, Unit, Model and RecordType. For a detail pane bind SelectedForecast to gallery selection.
Example Power Fx (adjust field names to actual SharePoint connector schema; canvas English locale):
```powerfx
// Gallery Items
SortByColumns(RevenueForecasts, "TargetMonth", SortOrder.Ascending)
// Submit button OnSelect (draft; test in tenant)
If(IsBlank(Trim(txtReason.Text)) || !IsNumeric(txtAmount.Text) || Value(txtAmount.Text)<0,
    Notify("Enter a valid amount and reason.", NotificationType.Error),
    IfError(Patch(RevenueAdjustments, Defaults(RevenueAdjustments),
        {Title: Text(GUID()), ForecastKey: galForecasts.Selected.Title,
         ProposedRevenueUSDMillions: Value(txtAmount.Text),
         Reason: Trim(txtReason.Text), RequesterEmail: User().Email,
         Status: {Value:"Pending"}}),
        Notify("Submission failed.", NotificationType.Error),
        Notify("Request submitted.", NotificationType.Success)))
```
If the list uses RequestID separately, populate it with a persisted GUID per draft and enforce uniqueness; retries must reuse the same GUID. Use an authorized reviewer flow rather than direct user-editable status. Add a read-only request gallery filtered on ForecastKey and show reviewer decision notes. Use this demo app for learning only until permissions and live flow tests pass.
