-- Q1. Cohort description: subjects, samples, deaths, median age.
SELECT
    (SELECT COUNT(*) FROM dm)                              AS subjects,
    (SELECT COUNT(*) FROM sm)                              AS samples,
    (SELECT COUNT(*) FROM ds WHERE vital_status = 'Dead')  AS deaths,
    (SELECT COUNT(*) FROM ds WHERE vital_status = 'Alive') AS alive;

-- Q2. Median follow up among subjects still alive, in years.
-- no median function in SQLite, take the middle value by offset
SELECT ROUND(os_days / 365.25, 2) AS median_followup_years
FROM ds
WHERE vital_status = 'Alive' AND os_days IS NOT NULL
ORDER BY os_days
LIMIT 1
OFFSET (SELECT COUNT(*) FROM ds WHERE vital_status = 'Alive' AND os_days IS NOT NULL) / 2;

-- Q3. Outcome by stage. Deaths and median survival per stage.
SELECT
    COALESCE(NULLIF(TRIM(t.stage), ''), 'not reported') AS stage,
    COUNT(*)                                            AS n,
    SUM(CASE WHEN d.vital_status = 'Dead' THEN 1 ELSE 0 END) AS deaths,
    ROUND(100.0 * SUM(CASE WHEN d.vital_status = 'Dead' THEN 1 ELSE 0 END) / COUNT(*), 1) AS death_pct,
    ROUND(AVG(d.os_days) / 365.25, 2)                   AS mean_followup_years
FROM tu t
JOIN ds d ON d.usubjid = t.usubjid
GROUP BY stage
ORDER BY n DESC;

-- Q4. One row per sample with subject, stage, outcome and immune group.
SELECT
    s.smid,
    s.sample_type,
    d.usubjid,
    d.sex,
    d.age,
    t.stage,
    ds.vital_status,
    ROUND(ds.os_days / 365.25, 2) AS followup_years,
    tme.grp                        AS immune_group,
    ROUND(tme.immune, 3)           AS immune_score
FROM sm s
JOIN dm  d   ON d.usubjid  = s.usubjid
LEFT JOIN tu t   ON t.usubjid  = s.usubjid
LEFT JOIN ds     ON ds.usubjid = s.usubjid
LEFT JOIN tme    ON tme.smid   = s.smid
ORDER BY s.smid
LIMIT 20;

-- Q5. Immune group against stage, as a cross table.
SELECT
    COALESCE(NULLIF(TRIM(t.stage), ''), 'not reported') AS stage,
    SUM(CASE WHEN tme.grp = 'Low'          THEN 1 ELSE 0 END) AS low,
    SUM(CASE WHEN tme.grp = 'Intermediate' THEN 1 ELSE 0 END) AS intermediate,
    SUM(CASE WHEN tme.grp = 'High'         THEN 1 ELSE 0 END) AS high,
    SUM(CASE WHEN tme.grp = 'Very high'    THEN 1 ELSE 0 END) AS very_high
FROM tme
JOIN sm s ON s.smid = tme.smid
LEFT JOIN tu t ON t.usubjid = s.usubjid
GROUP BY stage
ORDER BY stage;

-- Q6. Deaths by immune group.
SELECT
    tme.grp                                                  AS immune_group,
    COUNT(*)                                                 AS n,
    SUM(CASE WHEN d.vital_status = 'Dead' THEN 1 ELSE 0 END) AS deaths,
    ROUND(100.0 * SUM(CASE WHEN d.vital_status = 'Dead' THEN 1 ELSE 0 END) / COUNT(*), 1) AS death_pct
FROM tme
JOIN sm s ON s.smid = tme.smid
JOIN ds d ON d.usubjid = s.usubjid
GROUP BY tme.grp
ORDER BY death_pct DESC;

-- Q7. QC summary.
SELECT check_id, severity, COUNT(*) AS findings
FROM qc_findings
GROUP BY check_id, severity
ORDER BY CASE severity WHEN 'error' THEN 1 WHEN 'warning' THEN 2 ELSE 3 END, findings DESC;
