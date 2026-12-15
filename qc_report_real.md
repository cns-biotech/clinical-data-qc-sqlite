# Data quality report

Database: `real.db`. Date: 2026-12-15.
Subjects: 471. Samples: 481.

Errors: 488. Warnings: 42. Notes: 0.

| Check | Severity | Table | Records | What it means |
|---|---|---|---|---|
| CONS002 | error | ds | 471 | survival time empty or not positive |
| MISS002 | error | dm | 9 | age missing |
| DATE002 | error | ds | 4 | negative days to last follow up |
| DATE003 | error | ds | 2 | dead but no date of death |
| MISS001 | error | dm | 1 | sex missing |
| MISS003 | error | ds | 1 | vital status missing |
| MISS004 | warning | tu | 39 | pathologic stage missing |
| RANGE002 | warning | tu | 3 | Breslow depth outside 0 to 100 mm |

## Examples

**CONS002** (471 records)

- `TCGA-3N-A9WB`: survival time is empty or not positive
- `TCGA-3N-A9WC`: survival time is empty or not positive
- `TCGA-3N-A9WD`: survival time is empty or not positive
- and 468 more

**MISS002** (9 records)

- `TCGA-D3-A3C1`: age is missing
- `TCGA-D3-A3C3`: age is missing
- `TCGA-D3-A51G`: age is missing
- and 6 more

**DATE002** (4 records)

- `TCGA-EB-A430`: days to last follow up is negative: -2
- `TCGA-EB-A4P0`: days to last follow up is negative: -2
- `TCGA-EB-A6QZ`: days to last follow up is negative: -3
- and 1 more

**DATE003** (2 records)

- `TCGA-D3-A8GO`: vital status is Dead but days to death is empty
- `TCGA-ER-A19O`: vital status is Dead but days to death is empty

**MISS001** (1 records)

- `TCGA-GN-A261`: sex is missing

**MISS003** (1 records)

- `TCGA-GN-A261`: vital status is missing

**MISS004** (39 records)

- `TCGA-D9-A148`: pathologic stage is missing
- `TCGA-D9-A149`: pathologic stage is missing
- `TCGA-D9-A1JW`: pathologic stage is missing
- and 36 more

**RANGE002** (3 records)

- `TCGA-D3-A51G`: Breslow depth outside 0 to 100 mm: 0.0
- `TCGA-D3-A51K`: Breslow depth outside 0 to 100 mm: 0.0
- `TCGA-EE-A29W`: Breslow depth outside 0 to 100 mm: 0.0

