# Data quality report

Database: `skcm.db`. Date: 2026-12-15.
Subjects: 60. Samples: 61.

Errors: 14. Warnings: 28. Notes: 0.

| Check | Severity | Table | Records | What it means |
|---|---|---|---|---|
| CONS001 | error | ds | 2 | event flag disagrees with vital status |
| CONS002 | error | ds | 2 | survival time empty or not positive |
| CT001 | error | dm | 1 | sex outside the code list |
| CT002 | error | ds | 1 | vital status outside the code list |
| CT004 | error | tme | 1 | immune group outside the code list |
| DATE001 | error | ds | 1 | negative days to death |
| DATE003 | error | ds | 1 | dead but no date of death |
| DATE004 | error | ds | 1 | alive but a date of death is present |
| MISS001 | error | dm | 1 | sex missing |
| MISS002 | error | dm | 1 | age missing |
| MISS003 | error | ds | 1 | vital status missing |
| RANGE001 | error | dm | 1 | age outside 0 to 120 |
| DATE005 | warning | ds | 12 | death earlier than last contact |
| MISS004 | warning | tu | 11 | pathologic stage missing |
| CONS003 | warning | ds | 1 | survival time disagrees with days to death |
| CT003 | warning | tu | 1 | stage outside the AJCC code list |
| DUP001 | warning | sm | 1 | more than one sample of the same type per subject |
| RANGE002 | warning | tu | 1 | Breslow depth outside 0 to 100 mm |
| RANGE003 | warning | ds | 1 | follow up longer than 40 years |

## Examples

**CONS001** (2 records)

- `TCGA-AA-1008`: event flag 0 does not match vital status Unknown
- `TCGA-AA-1020`: event flag 1 does not match vital status Alive

**CONS002** (2 records)

- `TCGA-AA-1003`: survival time is empty or not positive
- `TCGA-AA-1021`: survival time is empty or not positive

**CT001** (1 records)

- `TCGA-AA-1007`: sex is not MALE or FEMALE: M

**CT002** (1 records)

- `TCGA-AA-1008`: vital status is not Alive or Dead: Unknown

**CT004** (1 records)

- `TCGA-AA-1000-01`: group label is not one of the four expected: Unknown

**DATE001** (1 records)

- `TCGA-AA-1003`: days to death is negative: -5

**DATE003** (1 records)

- `TCGA-AA-1004`: vital status is Dead but days to death is empty

**DATE004** (1 records)

- `TCGA-AA-1005`: vital status is Alive but days to death is filled

**MISS001** (1 records)

- `TCGA-AA-1000`: sex is missing

**MISS002** (1 records)

- `TCGA-AA-1001`: age is missing

**MISS003** (1 records)

- `TCGA-AA-1002`: vital status is missing

**RANGE001** (1 records)

- `TCGA-AA-1006`: age outside 0 to 120: 150

**DATE005** (12 records)

- `TCGA-AA-1003`: death at day -5 is earlier than last contact at day 1396
- `TCGA-AA-1005`: death at day 400 is earlier than last contact at day 1368
- `TCGA-AA-1009`: death at day 279 is earlier than last contact at day 737
- and 9 more

**MISS004** (11 records)

- `TCGA-AA-1004`: pathologic stage is missing
- `TCGA-AA-1014`: pathologic stage is missing
- `TCGA-AA-1019`: pathologic stage is missing
- and 8 more

**CONS003** (1 records)

- `TCGA-AA-1021`: survival time 0 does not match days to death 2944

**CT003** (1 records)

- `TCGA-AA-1009`: stage is not a known AJCC value: Stage V

**DUP001** (1 records)

- `TCGA-AA-1012`: subject has 2 samples of type Primary Tumor

**RANGE002** (1 records)

- `TCGA-AA-1010`: Breslow depth outside 0 to 100 mm: 250.0

**RANGE003** (1 records)

- `TCGA-AA-1022`: follow up longer than 40 years: 20000

