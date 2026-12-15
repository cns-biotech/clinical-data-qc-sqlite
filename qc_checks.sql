-- Edit checks. Severity: error, warning, info.

DELETE FROM qc_findings;

-- required fields

INSERT INTO qc_findings
SELECT 'MISS001', 'error', 'dm', usubjid, 'sex is missing'
FROM dm WHERE sex IS NULL OR TRIM(sex) = '';

INSERT INTO qc_findings
SELECT 'MISS002', 'error', 'dm', usubjid, 'age is missing'
FROM dm WHERE age IS NULL;

INSERT INTO qc_findings
SELECT 'MISS003', 'error', 'ds', usubjid, 'vital status is missing'
FROM ds WHERE vital_status IS NULL OR TRIM(vital_status) = '';

INSERT INTO qc_findings
SELECT 'MISS004', 'warning', 'tu', usubjid, 'pathologic stage is missing'
FROM tu WHERE stage IS NULL OR TRIM(stage) = '';

INSERT INTO qc_findings
SELECT 'MISS005', 'error', 'dm', d.usubjid, 'subject has no disposition record'
FROM dm d LEFT JOIN ds ON ds.usubjid = d.usubjid
WHERE ds.usubjid IS NULL;

-- duplicates and referential integrity

INSERT INTO qc_findings
SELECT 'DUP001', 'warning', 'sm', usubjid,
       'subject has ' || COUNT(*) || ' samples of type ' || COALESCE(sample_type, 'unknown')
FROM sm GROUP BY usubjid, sample_type HAVING COUNT(*) > 1;

INSERT INTO qc_findings
SELECT 'REF001', 'error', 'sm', s.smid, 'sample points at a subject that is not in dm'
FROM sm s LEFT JOIN dm d ON d.usubjid = s.usubjid
WHERE d.usubjid IS NULL;

INSERT INTO qc_findings
SELECT 'REF002', 'error', 'tme', t.smid, 'analysis result points at a sample that is not in sm'
FROM tme t LEFT JOIN sm s ON s.smid = t.smid
WHERE s.smid IS NULL;

INSERT INTO qc_findings
SELECT 'REF003', 'info', 'dm', d.usubjid, 'subject has no sample'
FROM dm d LEFT JOIN sm s ON s.usubjid = d.usubjid
WHERE s.smid IS NULL;

-- date and time logic

INSERT INTO qc_findings
SELECT 'DATE001', 'error', 'ds', usubjid, 'days to death is negative: ' || days_to_death
FROM ds WHERE days_to_death < 0;

INSERT INTO qc_findings
SELECT 'DATE002', 'error', 'ds', usubjid, 'days to last follow up is negative: ' || days_to_last_followup
FROM ds WHERE days_to_last_followup < 0;

INSERT INTO qc_findings
SELECT 'DATE003', 'error', 'ds', usubjid, 'vital status is Dead but days to death is empty'
FROM ds WHERE vital_status = 'Dead' AND days_to_death IS NULL;

INSERT INTO qc_findings
SELECT 'DATE004', 'error', 'ds', usubjid, 'vital status is Alive but days to death is filled'
FROM ds WHERE vital_status = 'Alive' AND days_to_death IS NOT NULL;

INSERT INTO qc_findings
SELECT 'DATE005', 'warning', 'ds', usubjid,
       'death at day ' || days_to_death || ' is earlier than last contact at day ' || days_to_last_followup
FROM ds
WHERE days_to_death IS NOT NULL AND days_to_last_followup IS NOT NULL
  AND days_to_death < days_to_last_followup;

-- ranges

INSERT INTO qc_findings
SELECT 'RANGE001', 'error', 'dm', usubjid, 'age outside 0 to 120: ' || age
FROM dm WHERE age IS NOT NULL AND (age < 0 OR age > 120);

INSERT INTO qc_findings
SELECT 'RANGE002', 'warning', 'tu', usubjid, 'Breslow depth outside 0 to 100 mm: ' || breslow_depth
FROM tu WHERE breslow_depth IS NOT NULL AND (breslow_depth <= 0 OR breslow_depth > 100);

INSERT INTO qc_findings
SELECT 'RANGE003', 'warning', 'ds', usubjid, 'follow up longer than 40 years: ' || os_days
FROM ds WHERE os_days IS NOT NULL AND os_days > 14600;

-- controlled terminology

INSERT INTO qc_findings
SELECT 'CT001', 'error', 'dm', usubjid, 'sex is not MALE or FEMALE: ' || sex
FROM dm WHERE sex IS NOT NULL AND UPPER(sex) NOT IN ('MALE', 'FEMALE');

INSERT INTO qc_findings
SELECT 'CT002', 'error', 'ds', usubjid, 'vital status is not Alive or Dead: ' || vital_status
FROM ds WHERE vital_status IS NOT NULL AND vital_status NOT IN ('Alive', 'Dead');

INSERT INTO qc_findings
SELECT 'CT003', 'warning', 'tu', usubjid, 'stage is not a known AJCC value: ' || stage
FROM tu
WHERE stage IS NOT NULL AND TRIM(stage) <> ''
  AND stage NOT IN ('Stage 0','Stage I','Stage IA','Stage IB','Stage II','Stage IIA',
                    'Stage IIB','Stage IIC','Stage III','Stage IIIA','Stage IIIB',
                    'Stage IIIC','Stage IV','I/II NOS');

INSERT INTO qc_findings
SELECT 'CT004', 'error', 'tme', smid, 'group label is not one of the four expected: ' || grp
FROM tme
WHERE grp IS NOT NULL AND grp NOT IN ('Low', 'Intermediate', 'High', 'Very high');

-- cross table consistency

INSERT INTO qc_findings
SELECT 'CONS001', 'error', 'ds', usubjid,
       'event flag ' || os_event || ' does not match vital status ' || vital_status
FROM ds
WHERE os_event IS NOT NULL AND vital_status IS NOT NULL
  AND ((os_event = 1 AND vital_status <> 'Dead') OR (os_event = 0 AND vital_status <> 'Alive'));

INSERT INTO qc_findings
SELECT 'CONS002', 'error', 'ds', usubjid, 'survival time is empty or not positive'
FROM ds WHERE os_days IS NULL OR os_days <= 0;

INSERT INTO qc_findings
SELECT 'CONS003', 'warning', 'ds', usubjid,
       'survival time ' || os_days || ' does not match days to death ' || days_to_death
FROM ds
WHERE vital_status = 'Dead' AND days_to_death IS NOT NULL AND os_days IS NOT NULL
  AND ABS(os_days - days_to_death) > 1;
