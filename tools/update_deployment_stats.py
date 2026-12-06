#!/usr/bin/env python3
"""Refresh the README with aggregate-only, read-only screening statistics."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
import re
import sqlite3
import tempfile
import os

BEGIN = "<!-- RCS-STATS:BEGIN -->"
END = "<!-- RCS-STATS:END -->"
EVENT_LABELS = {
    "rejected": "Recipient-name checks rejected",
    "blocked": "Number or prefix blocked",
    "passed": "Recipient-name checks passed",
    "trusted": "Trusted-number bypasses",
    "error": "Recognition errors logged",
    "empty": "Empty recognition results (including retries)",
    "unknown": "Unknown-number lookups",
    "other": "Other log events",
}
CALL_LABELS = {
    "rejected": "Recipient-name rejection recorded",
    "blocked": "Number or prefix block recorded",
    "passed": "Successful recipient check recorded",
    "trusted": "Trusted-number bypass recorded",
    "error": "Recognition error recorded",
    "undecided": "No definitive decision recorded",
    "multiple": "Multiple decision types recorded",
}


def summarize(path):
    """Return only date-level coverage and aggregate counts; never select caller data."""
    uri = Path(path).resolve(strict=True).as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True, timeout=5)) as conn:
        conn.execute("PRAGMA query_only=ON")
        conn.execute("BEGIN")
        columns = {row[1] for row in conn.execute("PRAGMA table_info(call_log)")}
        if not {"ts", "action", "call_id"}.issubset(columns):
            raise ValueError("Required screening log columns are unavailable")
        total, start, end, dated = conn.execute(
            "SELECT COUNT(*), MIN(date(ts)), MAX(date(ts)), COUNT(date(ts)) FROM call_log"
        ).fetchone()
        if not total or dated != total:
            raise ValueError("Empty log or invalid date coverage; refusing to publish")
        events = dict(conn.execute("""
            SELECT CASE
                WHEN action = 'recognize:reject' THEN 'rejected'
                WHEN action = 'lookup:blocked' THEN 'blocked'
                WHEN action = 'recognize:pass' THEN 'passed'
                WHEN action = 'lookup:trusted' THEN 'trusted'
                WHEN action LIKE 'recognize:error:%' THEN 'error'
                WHEN action = 'recognize:empty' THEN 'empty'
                WHEN action = 'lookup:unknown' THEN 'unknown'
                ELSE 'other' END AS category, COUNT(*)
            FROM call_log GROUP BY category
        """))
        legacy, legacy_start, legacy_end = conn.execute("""
            SELECT COUNT(*), MIN(date(ts)), MAX(date(ts)) FROM call_log
            WHERE call_id IS NULL OR TRIM(call_id) = ''
        """).fetchone()
        identified, identified_start, identified_end = conn.execute("""
            SELECT COUNT(*), MIN(date(ts)), MAX(date(ts)) FROM call_log
            WHERE call_id IS NOT NULL AND TRIM(call_id) <> ''
        """).fetchone()
        calls = dict(conn.execute("""
            WITH grouped AS (
                SELECT
                    MAX(CASE WHEN action = 'recognize:reject' THEN 1 ELSE 0 END) AS rejected,
                    MAX(CASE WHEN action = 'lookup:blocked' THEN 1 ELSE 0 END) AS blocked,
                    MAX(CASE WHEN action = 'recognize:pass' THEN 1 ELSE 0 END) AS passed,
                    MAX(CASE WHEN action = 'lookup:trusted' THEN 1 ELSE 0 END) AS trusted,
                    MAX(CASE WHEN action LIKE 'recognize:error:%' THEN 1 ELSE 0 END) AS error
                FROM call_log
                WHERE call_id IS NOT NULL AND TRIM(call_id) <> ''
                GROUP BY TRIM(call_id)
            )
            SELECT CASE
                WHEN rejected + blocked + passed + trusted + error > 1 THEN 'multiple'
                WHEN rejected THEN 'rejected'
                WHEN blocked THEN 'blocked'
                WHEN passed THEN 'passed'
                WHEN trusted THEN 'trusted'
                WHEN error THEN 'error'
                ELSE 'undecided' END AS category, COUNT(*)
            FROM grouped GROUP BY category
        """))
    if sum(events.values()) != total or legacy + identified != total:
        raise ValueError("Aggregate totals do not reconcile")
    if sum(calls.values()) > identified:
        raise ValueError("Call totals do not reconcile")
    return dict(total=total, start=start, end=end, events=events,
                legacy=legacy, legacy_start=legacy_start, legacy_end=legacy_end,
                identified=identified, identified_start=identified_start,
                identified_end=identified_end, calls=calls)


def render(stats, as_of):
    calls = stats["calls"]
    call_total = sum(calls.values())
    out = [
        BEGIN,
        f'<!-- RCS-STATS-TOTAL events={stats["total"]} calls={call_total} -->',
        "## Live deployment statistics",
        "",
        f'**Log coverage:** {stats["start"]} through {stats["end"]} (UTC dates).',
        "",
        f'**Snapshot:** {as_of} (UTC); refreshed daily from an active household installation.',
        "",
        "### Cumulative screening activity",
        "",
        "| Recorded event | Count |",
        "| --- | ---: |",
    ]
    for key, label in EVENT_LABELS.items():
        out.append(f'| {label} | {stats["events"].get(key, 0):,} |')
    out.extend([
        f'| **Total log events** | **{stats["total"]:,}** |',
        "",
        "These are log events, not unique calls or callers. A single call can generate multiple events.",
        "",
        "### Individually tracked calls",
        "",
    ])
    if stats["legacy"]:
        out.extend([
            f'{stats["legacy"]:,} older log events ({stats["legacy_start"]} through {stats["legacy_end"]}) lack call IDs and are excluded from the per-call breakdown.',
            "",
        ])
    if call_total:
        out.extend([
            f'**{call_total:,} distinct call IDs** recorded from {stats["identified_start"]} through {stats["identified_end"]}.',
            "",
            "| Recorded call-level decision | Calls |",
            "| --- | ---: |",
        ])
        for key, label in CALL_LABELS.items():
            out.append(f"| {label} | {calls.get(key, 0):,} |")
        out.extend([f"| **Total tracked calls** | **{call_total:,}** |", ""])
    else:
        out.extend(["No per-call identifiers have been recorded yet.", ""])
    out.extend([
        "A rejection is a screening outcome, not proof that a caller was a scammer. "
        "A pass or trusted-number bypass is not proof of caller identity or successful connection. "
        "Recognition errors may take the configured fail-open path; calls without a recorded "
        "definitive decision are not counted as explicit rejections. The figures do not establish "
        "a fraud-prevention rate or guarantee protection.",
        "",
        "Only aggregate counts and date-level coverage are published; no names, telephone numbers, "
        "transcripts, recordings, call IDs, or individual call timestamps are included.",
        END,
    ])
    return "\n".join(out)


def update(text, stats, as_of):
    if text.count(BEGIN) != 1 or text.count(END) != 1:
        raise ValueError("README statistics markers are missing or duplicated")
    start, end = text.index(BEGIN), text.index(END)
    if end <= start:
        raise ValueError("README statistics markers are out of order")
    old_section = text[start:end]
    old = re.search(r"<!-- RCS-STATS-TOTAL events=(\d+) calls=(\d+) -->", old_section)
    if old and (stats["total"] < int(old[1]) or sum(stats["calls"].values()) < int(old[2])):
        raise ValueError("Cumulative log counts decreased; operator review required")
    return text[:start] + render(stats, as_of) + text[end + len(END):]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--readme", required=True, type=Path)
    args = parser.parse_args()
    if not args.readme.is_file() or args.readme.is_symlink():
        raise ValueError("README must be a regular file")
    stats = summarize(args.db)
    old = args.readme.read_text(encoding="utf-8")
    new = update(old, stats, datetime.now(timezone.utc).date().isoformat())
    if old == new:
        print("Aggregate statistics unchanged.")
        return
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=args.readme.parent, delete=False) as stream:
            tmp = Path(stream.name)
            stream.write(new)
        tmp.chmod(args.readme.stat().st_mode & 0o777)
        os.replace(tmp, args.readme)
    finally:
        if tmp is not None and tmp.exists():
            tmp.unlink()
    print("README aggregate statistics refreshed.")


if __name__ == "__main__":
    main()
