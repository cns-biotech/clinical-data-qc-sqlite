# Clinical data QC on the TCGA melanoma cohort

TCGA is not a clinical trial, but its clinical files carry the same fields a trial
carries: subjects, samples, staging, follow up, outcome. This project loads them into a
relational database with keys, runs a set of edit checks against it and reports what is
wrong. The analysis of the same cohort is in a separate repository. The question here is
whether the data can be trusted, not what it shows.

SQLite, so there is no server to install. Loading needs pandas.

## Schema

Five tables. Names follow CDISC SDTM domains where one fits (DM demographics, DS
disposition), which is a naming convention and not a conformant submission.

| Table | One row is | Holds |
|---|---|---|
| `dm` | a subject | age, sex, race |
| `sm` | a sample | type, tissue site, the subject it came from |
| `tu` | a subject | stage, Breslow depth, ulceration |
| `ds` | a subject | vital status, days to death, days to last contact, survival time |
| `tme` | a sample | immune and stromal score, cluster, group |
| `qc_findings` | a finding | output of the checks |

```mermaid
erDiagram
    dm ||--o{ sm : "has samples"
    dm ||--|| tu : "has tumour record"
    dm ||--|| ds : "has outcome"
    sm ||--o| tme : "has analysis result"
```

`sm`, `tu` and `ds` reference `dm`, `tme` references `sm`. SQLite enforces foreign keys
only when asked, so the loader sets `PRAGMA foreign_keys = ON`.

Splitting by grain is what makes the checks possible. A rule like "a subject has exactly
one outcome" cannot be stated against the source file, where the subject is not a row.

## Checks

24 edit checks in `qc_checks.sql`, each writing its hits into `qc_findings` with a
severity of error, warning or info. They cover required fields, duplicates and
referential integrity, date logic, ranges, code lists, and agreement between fields that
describe the same thing. `run_qc.py` writes the report and exits 1 when anything at error
level is present, so it can gate a pipeline instead of only being read.

Ranges and code lists here are my own, taken from what the fields mean. In a real study
they come from the protocol and the data management plan.

## Running

```
python make_demo_data.py --out demo_data
python load_data.py --data-dir demo_data --db skcm.db
python run_qc.py --db skcm.db --out qc_report.md
```

`make_demo_data.py` writes a synthetic cohort with defects planted in it, so the pipeline
runs with no downloads. For the real cohort, point `--data-dir` at a folder with
`SKCM_clinicalMatrix` and `SKCM_survival.txt` from UCSC Xena and `skcm_tme_subtypes.csv`
from the analysis repository.

Column names in the Xena files have changed over the years, so the loader resolves each
field through a list of candidate names and prints what it matched. A field it cannot
find is loaded empty and the checks report it. Source vocabularies are mapped to the
study code list on the way in, LIVING to Alive and DECEASED to Dead; a value outside the
mapping passes through and CT002 reports it.

`analysis_queries.sql` has seven queries over the loaded database, from cohort counts to
the sample level join of clinical data with the analysis result.

## Results

On the demo cohort of 60 subjects and 61 samples with 17 planted defects, every defect
was caught by the check written for it: 14 errors and 28 warnings. The report is in
`qc_report_demo.md`.

On the real cohort, 471 subjects and 481 samples, the checks returned 488 errors and 42
warnings. Most of that is one thing: 471 subjects have no survival time, because the
survival file was unavailable at the time of the run. The remaining 17 errors and all 42
warnings are defects in the clinical table.

The full report is in `qc_report_real.md`.

| Check | Records | What it found |
|---|---|---|
| MISS002 | 9 | no age at diagnosis |
| DATE002 | 4 | negative days to last contact, down to minus three |
| DATE003 | 2 | recorded as dead with no date of death |
| MISS001 | 1 | no sex |
| MISS003 | 1 | no vital status |
| MISS004 | 39 | no pathologic stage |
| RANGE002 | 3 | Breslow depth outside a plausible range |

One subject, TCGA-GN-A261, accounts for three of those on its own: no sex, no age, no
vital status. It is an empty record and nothing should be computed from it.

The other 17 checks returned nothing. Worth naming: no stage outside the AJCC list, no
duplicate samples of the same type, and no death recorded earlier than the last contact,
which was the one I expected to misfire on this cohort.

One check was wrong before it was right. The code list for vital status started as Alive
and Dead, while TCGA records LIVING and DECEASED, so four checks that compare against it
could never match and returned zero. A check that is silently always empty is worse than
no check, and that is why the mapping now happens at load time, with anything unmapped
still reported.

## Limitations

TCGA has no protocol, no visit schedule and no treatment record, so the parts of a trial
database that deal with visits, dosing and adverse events have no counterpart here. When
a subject has several rows in the source table the loader keeps the first and does not
reconcile the difference. SQLite types are advisory, so the checks do work that column
types would do in PostgreSQL.

## Files

```
schema.sql           tables, keys, indexes
load_data.py         reads the source files and fills the database
qc_checks.sql        the edit checks
run_qc.py            runs them and writes the report
analysis_queries.sql queries over the loaded data
make_demo_data.py    synthetic cohort with planted defects
qc_report_demo.md    report from the demo cohort
qc_report_real.md    report from the TCGA cohort
```
