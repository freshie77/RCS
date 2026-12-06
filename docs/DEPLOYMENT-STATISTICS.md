# Deployment statistics

The README contains aggregate screening statistics from an active household installation. The project owner authorized a daily update; these counts are not a scam-detection study, a measure of unique callers, or a guarantee that legitimate calls connected.

## Measurement

- Cumulative event counts include lookup, recognition and retry records. A single call can generate multiple events.
- Distinct nonempty call identifiers support a separate call-level breakdown. Historical records without identifiers are retained in the event totals, not guessed into unique calls.
- Calls with multiple distinct decision types, or without a definitive logged decision, are reported separately. In particular, an empty transcript or a lookup without a later result does not by itself establish rejection or connection.
- Only date-level coverage and aggregate counts are rendered. Raw caller data, identifiers, timestamps, free-form action details and recordings are not exported.
- The database is opened read-only with a consistent SQLite read transaction. The updater refuses empty logs, invalid date coverage, incompatible schemas, duplicate/missing README section markers, or a decrease in cumulative totals. Such failures require review rather than publishing misleading data.

## Reproducible updater

Run synthetic tests from the repository root:

```sh
python3 -B -m unittest discover -s tests -v
```

To refresh the managed README section from an authorized local database:

```sh
python3 -B tools/update_deployment_stats.py --db /path/to/local/screening.db --readme README.md
```

The database path is supplied locally; do not add the database or its configuration to the repository. The updater does not access the network. On a given UTC date, repeating it against unchanged data produces identical README content.

The production scheduler is maintained locally on the deployment host, outside the release repository. It uses a reviewed installed copy of the updater, a fresh checkout, a lock, and a normal non-force Git push; it does not execute code from newly fetched commits. It may retry when a concurrent repository update prevents the push. Only the managed README section is changed. The daily snapshot date is refreshed even when the underlying counts remain unchanged; reruns on the same date with unchanged counts create no commit.

If updates fail, keep the last verified statistics visible, inspect the local reporting service logs, and correct the underlying issue. Do not remove the cumulative-count safeguard to hide a log rotation or loss of records. Review any deliberate reset of coverage before updating the published figures.

No public release, license grant, new deployment, or access to private source data is authorized by the reporting process.
