# Forecast Review & Approval System

Independent portfolio project | Microsoft SharePoint / Lists · Power Apps · Power Fx · Python · SQLite

A forecast review prototype designed to preserve model-generated forecasts while enabling proposed adjustments, documented review decisions and traceable forecast versions.

## Project highlights

| Component | Implementation status |
|---|---|
| Original SharePoint Lists | Created with 18 synthetic inventory forecasts and a separate adjustment list |
| Power Apps canvas app | Saved prototype connected to the original lists; tested with sample review decisions |
| RevenueForecasts list | Separate import of 15 model-generated revenue records from the forecasting project |
| Local review engine | Working Python/SQLite simulator; separate from Microsoft services |
| Automated checks | Seven local workflow and data-integrity tests |
| Power Automate | Deployment design and instructions, not a deployed flow |
| Revenue-specific Power Apps extension | Design and setup instructions, not connected to a live app |

The Microsoft app is an account-scoped prototype, not a production system or downloadable app package. The repository contains the schemas, formulas, example data and reproducible local implementation; private tenant links and user identities are intentionally omitted.

## Workflow

```mermaid
flowchart LR
  A[Original versioned forecast] --> B[Submit proposed change and reason]
  B --> C[Pending review]
  C --> D{Reviewer decision}
  D -->|Approve| E[Effective forecast uses approved value]
  D -->|Reject| F[Original remains effective]
  C --> G[Audit history]
  E --> G
  F --> G
```

### Data and implementation

- Original application: two SharePoint lists, `Forecasts` and `ForecastAdjustments`, with versioned keys and synthetic inventory quantities.
- Separate revenue data: 12 historical replay and 3 forward-forecast records derived from the [Retail Demand Forecasting research project](https://github.com/estella1221/Retail-Demand-Forecasting). Revenue is measured in USD millions, not inventory units.
- Local simulator: validates requests, makes identical retries idempotent, prevents self-approval and multiple approvals per forecast key, and protects original forecast rows and audit events from update/delete.
- Demo results: three illustrative requests, one approved, one rejected and one pending. They are synthetic decisions, not actual business adjustments.

## Run the local demo

Python 3.9+; no third-party dependencies.

```bash
python workflow/review_engine.py
python -m unittest discover -s tests -v
```

The demo writes `data/WorkflowDemo.csv`. The local workflow is not a replacement for tenant permissions or Microsoft cloud automation.

## Files

| Path | Purpose |
|---|---|
| [docs/SETUP.md](docs/SETUP.md) | Microsoft Lists schema and canvas app setup |
| [docs/POWER_FX.md](docs/POWER_FX.md) | Power Fx formulas for the original inventory prototype |
| [data/forecasts.csv](data/forecasts.csv) | 18 synthetic inventory forecasts |
| [data/RevenueForecasts.csv](data/RevenueForecasts.csv) | 15 model-generated revenue snapshots |
| [data/WorkflowDemo.csv](data/WorkflowDemo.csv) | Local demonstration output |
| [workflow/review_engine.py](workflow/review_engine.py) | SQLite reference implementation |
| [workflow/PowerApps_RevenueUpgrade.md](workflow/PowerApps_RevenueUpgrade.md) | Separate revenue app design |
| [workflow/PowerAutomate_deployment.md](workflow/PowerAutomate_deployment.md) | Approval automation implementation plan |
| [tests/ACCEPTANCE_TESTS.md](tests/ACCEPTANCE_TESTS.md) | Original Microsoft app acceptance checklist; individual cases require documented verification |
| [tests/test_review_workflow.py](tests/test_review_workflow.py) | Local automated checks |
| [tests/results.txt](tests/results.txt) | Saved local test run |

## Limitations and next steps

The initial canvas app is a trusted single-user prototype. Production deployment requires service-side permissions, concurrency handling, identity validation, version-history configuration and live flow testing. The local simulator's audit controls protect changes through the demonstrated database logic, not against administrators with direct database access. Future actuals must remain missing until observed; exclude forward records from accuracy calculations. Do not mix original inventory units and revenue values. The two Microsoft implementations are not yet connected end to end.

The public repository uses synthetic decisions and public forecasting data only.
