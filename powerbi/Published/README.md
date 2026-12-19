# Hourly bike demand | Power BI

Author: Chitrang

Open [BikeShare.pbix](BikeShare.pbix) in Power BI Desktop. The data snapshot is embedded. No refresh or sign-in is required to explore it locally.

Hourly rentals   /   2011–2012   /   Observed hours only. Use day type and weather to compare demand.

- **Executive Summary**: filter the four cards and two charts using the three dropdowns. Select a chart mark to cross-filter.
- **Deep Dive**: compare the distributions and use the segment table to inspect the underlying groups.
- **Details**: filter and sort individual records. Filters are local to each page.

## Validation

Saved with Power BI Desktop and reopened as a PBIX. Checked all three page views, the embedded model, and 12 DAX measures against independent aggregations of the analysis records, overall and in each of 5 dimension filters. Filter definitions, DAX queries and expected results are in [checks.json](checks.json). Displayed values can be rounded.

SHA-256: `13682bbdc7ebce77efc79f1b2d2da14180fdc3267d5f03ca454849ecf0bd70c2`

## Measures and full-sample values

- **Rides per hour**: `AVERAGE(Activity[Rental count])` — 189.463088
- **Total rides**: `SUM(Activity[Rental count])` — 3,292,679
- **Casual rides**: `SUM(Activity[Casual])` — 620,017
- **Member rides**: `SUM(Activity[Registered])` — 2,672,662
- **Casual share**: `DIVIDE([Casual rides], [Total rides])` — 0.188302
- **Hours observed**: `COUNTROWS(Activity)` — 17,379
- **Peak demand**: `MAX(Activity[Rental count])` — 977
- **Median demand**: `MEDIAN(Activity[Rental count])` — 142
- **Member share**: `DIVIDE([Member rides], [Total rides])` — 0.811698
- **Days observed**: `DISTINCTCOUNT(Activity[Date])` — 731
- **Average temperature**: `AVERAGE(Activity[Temperature C])` — 20.376474
- **Rides per reporting day**: `DIVIDE([Total rides], [Days observed])` — 4,504.348837

## Editable project

The [BikeShare.pbip](BikeShare.pbip) here is the source for this report. The original scaffold one directory up is separate. The csv folder is a snapshot. To refresh on another computer, update the local File.Contents paths in Power Query or the source TMDL tables to that folder, then use Home → Refresh. Rebuilding the repository's original analysis does not overwrite this release.
