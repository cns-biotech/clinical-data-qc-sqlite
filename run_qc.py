"""Run the edit checks and write a report. Exit code 1 if any error level finding.

python run_qc.py --db skcm.db --out qc_report.md
"""

import argparse
import sqlite3
import sys
from datetime import date

CHECK_TEXT = {
    "MISS001": "sex missing",
    "MISS002": "age missing",
    "MISS003": "vital status missing",
    "MISS004": "pathologic stage missing",
    "MISS005": "subject without a disposition record",
    "DUP001": "more than one sample of the same type per subject",
    "REF001": "sample without a subject",
    "REF002": "analysis result without a sample",
    "REF003": "subject without a sample",
    "DATE001": "negative days to death",
    "DATE002": "negative days to last follow up",
    "DATE003": "dead but no date of death",
    "DATE004": "alive but a date of death is present",
    "DATE005": "death earlier than last contact",
    "RANGE001": "age outside 0 to 120",
    "RANGE002": "Breslow depth outside 0 to 100 mm",
    "RANGE003": "follow up longer than 40 years",
    "CT001": "sex outside the code list",
    "CT002": "vital status outside the code list",
    "CT003": "stage outside the AJCC code list",
    "CT004": "immune group outside the code list",
    "CONS001": "event flag disagrees with vital status",
    "CONS002": "survival time empty or not positive",
    "CONS003": "survival time disagrees with days to death",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="skcm.db")
    ap.add_argument("--checks", default="qc_checks.sql")
    ap.add_argument("--out", default="qc_report.md")
    ap.add_argument("--examples", type=int, default=3)
    args = ap.parse_args()

    con = sqlite3.connect(args.db)
    con.executescript(open(args.checks, encoding="utf-8").read())
    con.commit()

    counts = con.execute(
        "SELECT check_id, severity, table_name, COUNT(*) FROM qc_findings "
        "GROUP BY check_id, severity, table_name "
        "ORDER BY CASE severity WHEN 'error' THEN 1 WHEN 'warning' THEN 2 ELSE 3 END, "
        "COUNT(*) DESC"
    ).fetchall()

    totals = dict(con.execute(
        "SELECT severity, COUNT(*) FROM qc_findings GROUP BY severity").fetchall())
    subjects = con.execute("SELECT COUNT(*) FROM dm").fetchone()[0]
    samples = con.execute("SELECT COUNT(*) FROM sm").fetchone()[0]

    lines = [
        "# Data quality report",
        "",
        f"Database: `{args.db}`. Date: {date.today().isoformat()}.",
        f"Subjects: {subjects}. Samples: {samples}.",
        "",
        f"Errors: {totals.get('error', 0)}. "
        f"Warnings: {totals.get('warning', 0)}. "
        f"Notes: {totals.get('info', 0)}.",
        "",
        "| Check | Severity | Table | Records | What it means |",
        "|---|---|---|---|---|",
    ]
    for check_id, severity, table, n in counts:
        lines.append(f"| {check_id} | {severity} | {table} | {n} | "
                     f"{CHECK_TEXT.get(check_id, '')} |")

    if not counts:
        lines.append("| none | | | 0 | no check fired |")

    lines += ["", "## Examples", ""]
    for check_id, severity, table, n in counts:
        rows = con.execute(
            "SELECT key_value, detail FROM qc_findings WHERE check_id = ? LIMIT ?",
            (check_id, args.examples)).fetchall()
        lines.append(f"**{check_id}** ({n} records)")
        lines.append("")
        for key, detail in rows:
            lines.append(f"- `{key}`: {detail}")
        if n > len(rows):
            lines.append(f"- and {n - len(rows)} more")
        lines.append("")

    open(args.out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    con.close()

    errors = totals.get("error", 0)
    print(f"report written to {args.out}: "
          f"{errors} errors, {totals.get('warning', 0)} warnings, "
          f"{totals.get('info', 0)} notes")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
