# Canvas app starter formulas

These draft formulas use classic controls, English comma argument separators, the exact list/column names in SETUP.md, and a single-value lookup called Forecast. Validate them in Power Apps Studio; generated templates, locales and connector schemas may require edits.

## Screen 1: scrForecasts
Add classic Text input txtSearch, vertical gallery galForecasts, button btnAdjust, and button btnReview.
- galForecasts.Items:
```powerfx
SortByColumns(
    Filter(Forecasts, StartsWith(Product, txtSearch.Text) || StartsWith(Title, txtSearch.Text)),
    "Title", SortOrder.Ascending
)
```
- Gallery labels: ThisItem.Title, ThisItem.Product, Text(ThisItem.TargetMonth, "mmm yyyy"), ThisItem.ForecastVersion, Text(ThisItem.OriginalUnits, "0").
- btnAdjust.OnSelect:
```powerfx
Set(varForecast, galForecasts.Selected);
Reset(txtUnits);
Reset(txtReason);
Navigate(scrAdjust)
```
- btnReview.OnSelect: `Refresh(ForecastAdjustments); Navigate(scrReview)`

## Screen 2: scrAdjust
Add labels showing varForecast.Title and varForecast.OriginalUnits; do NOT place editable forecast fields. Add classic text inputs txtUnits (default: Text(varForecast.OriginalUnits)) and txtReason (default empty), button btnSubmit and back button.
- Optional adjustment percentage label:
```powerfx
If(
    IsNumeric(txtUnits.Text) && varForecast.OriginalUnits > 0,
    Text((Value(txtUnits.Text) - varForecast.OriginalUnits) / varForecast.OriginalUnits, "0.0%"),
    "N/A"
)
```
- btnSubmit.OnSelect:
```powerfx
If(
    IsBlank(varForecast.ID) || !IsNumeric(txtUnits.Text) || IsBlank(Trim(txtReason.Text)),
    Notify("Enter a valid forecast and reason.", NotificationType.Error),
    With({n: Value(txtUnits.Text)},
        If(
            n < 0 || RoundDown(n, 0) <> n,
            Notify("Enter nonnegative whole units.", NotificationType.Error),
            If(
                !IsBlank(LookUp(ForecastAdjustments, Title = varForecast.Title)),
                Notify("An adjustment already exists for this forecast version.", NotificationType.Warning),
                If(
                    IfError(
                        Patch(
                        ForecastAdjustments, Defaults(ForecastAdjustments),
                        {
                            Title: varForecast.Title,
                            Forecast: {Id: varForecast.ID, Value: varForecast.Title},
                            AdjustedUnits: n,
                            Reason: Trim(txtReason.Text),
                            Status: {Value: "Pending"}
                        }
                        ); true,
                        Notify("Save failed. Check connection and permissions.", NotificationType.Error); false
                    ),
                    Notify("Adjustment submitted.", NotificationType.Success);
                    Navigate(scrForecasts)
                )
            )
        )
    )
)
```
If the lookup requires the connector's exact record format, replace the Forecast value with `LookUp(Choices(ForecastAdjustments.Forecast), Id = varForecast.ID)`. The unique Title constraint in SharePoint, when configured, is more reliable than the app-side duplicate check alone.

## Screen 3: scrReview
Add galPending (vertical gallery), txtReviewComment (classic multiline text input), btnApprove, btnReject and back button.
- Gallery Items:
```powerfx
Filter(ForecastAdjustments, Status.Value = "Pending")
```
- Display ThisItem.Forecast.Value, ThisItem.AdjustedUnits, ThisItem.Reason, ThisItem.Status.Value.
- Show original forecast on the review screen using:
```powerfx
LookUp(Forecasts, ID = galPending.Selected.Forecast.Id, OriginalUnits)
```
- btnApprove.DisplayMode and btnReject.DisplayMode:
```powerfx
If(IsBlank(galPending.Selected.ID), DisplayMode.Disabled, DisplayMode.Edit)
```
- btnApprove.OnSelect:
```powerfx
If(
    IsBlank(galPending.Selected.ID),
    Notify("Select a pending adjustment.", NotificationType.Warning),
    If(
        IfError(
            Patch(ForecastAdjustments, galPending.Selected,
            {
                Status: {Value:"Approved"},
                ReviewedBy: User().Email,
                ReviewedAt: Now(),
                ReviewerComment: Trim(txtReviewComment.Text)
            }
            ); true,
            Notify("Approval failed.", NotificationType.Error); false
        ),
        Notify("Approved.", NotificationType.Success);
        Reset(txtReviewComment);
        Refresh(ForecastAdjustments)
    )
)
```
For btnReject.OnSelect, use the same formula with Status Rejected and matching notifications; require a nonblank review comment before Patch.
- Back button: `Navigate(scrForecasts)`

## Interpretation
An approved AdjustedUnits value is the prototype's approved forecast; pending or rejected adjustments do not supersede OriginalUnits. The app never Patch-es the Forecasts list. Separate reviewer permissions and server-side checks are required before production use; app buttons and User().Email are not security controls.
