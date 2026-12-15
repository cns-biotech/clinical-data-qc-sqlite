"""Build the SQLite database from the TCGA SKCM files.

python load_data.py --data-dir DIR --db skcm.db
"""

import argparse
import os
import sqlite3
import sys

import pandas as pd

# db field -> candidate column names in the source
CLINICAL_MAP = {
    "smid":        ["sampleID", "sample", "sample_id"],
    "usubjid":     ["_PATIENT", "patient_id", "bcr_patient_barcode"],
    "age":         ["age_at_initial_pathologic_diagnosis", "age_at_diagnosis"],
    "sex":         ["gender", "sex"],
    "race":        ["race", "race_list"],
    "stage":       ["pathologic_stage", "ajcc_pathologic_tumor_stage", "tumor_stage"],
    "breslow":     ["breslow_depth_value", "breslow_thickness"],
    "ulceration":  ["melanoma_ulceration_indicator", "ulceration_indicator"],
    "sample_type": ["sample_type", "sample_type_id"],
    "tissue_site": ["submitted_tumor_site", "tumor_tissue_site", "primary_site"],
    "vital":       ["vital_status", "_EVENT"],
    "dtd":         ["days_to_death", "_TIME_TO_EVENT"],
    "dtlf":        ["days_to_last_followup", "days_to_last_follow_up"],
}

# source vocabularies mapped to the study code list; anything else passes
# through unchanged so that CT002 reports it
VITAL_MAP = {
    "LIVING": "Alive", "ALIVE": "Alive", "0": "Alive",
    "DECEASED": "Dead", "DEAD": "Dead", "1": "Dead",
}


SURVIVAL_MAP = {
    "smid":    ["sample", "sampleID"],
    "os":      ["OS", "_EVENT"],
    "os_time": ["OS.time", "OS_time", "_TIME_TO_EVENT"],
}


def usable(path):
    """A file that is missing or empty is treated the same: absent."""
    return os.path.exists(path) and os.path.getsize(path) > 0


def resolve(df, mapping, required=()):
    found, missing = {}, []
    for field, candidates in mapping.items():
        hit = next((c for c in candidates if c in df.columns), None)
        if hit is None:
            missing.append(field)
        else:
            found[field] = hit
    print("   matched:", ", ".join(f"{k} -> {v}" for k, v in found.items()) or "nothing")
    if missing:
        print("   not found:", ", ".join(missing))
    for field in required:
        if field not in found:
            raise SystemExit(f"required field {field} not found, candidates were {mapping[field]}")
    return found


def col(df, found, field):
    if field in found:
        return df[found[field]]
    return pd.Series([None] * len(df), index=df.index)


def to_num(series):
    return pd.to_numeric(series, errors="coerce")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--db", default="skcm.db")
    ap.add_argument("--schema", default="schema.sql")
    args = ap.parse_args()

    clin_path = os.path.join(args.data_dir, "SKCM_clinicalMatrix")
    surv_path = os.path.join(args.data_dir, "SKCM_survival.txt")
    tme_path = os.path.join(args.data_dir, "skcm_tme_subtypes.csv")

    print("reading", clin_path)
    clin = pd.read_csv(clin_path, sep="\t", low_memory=False)
    cf = resolve(clin, CLINICAL_MAP, required=("smid",))

    surv = None
    if usable(surv_path):
        print("reading", surv_path)
        surv = pd.read_csv(surv_path, sep="\t")
        sf = resolve(surv, SURVIVAL_MAP, required=("smid",))
    else:
        print("no usable survival file, os_event and os_days stay empty")

    tme = None
    if usable(tme_path):
        print("reading", tme_path)
        tme = pd.read_csv(tme_path, index_col=0)
        tme.columns = [c.lower() for c in tme.columns]
        print("   columns:", tme.columns.tolist())
    else:
        print("no usable analysis result file, table tme stays empty")

    smid = col(clin, cf, "smid").astype(str)
    if "usubjid" in cf:
        usubjid = col(clin, cf, "usubjid").astype(str)
    else:
        print("   patient id derived from the first 12 characters of the barcode")
        usubjid = smid.str.slice(0, 12)

    work = pd.DataFrame({
        "smid": smid,
        "usubjid": usubjid,
        "age": to_num(col(clin, cf, "age")),
        "sex": col(clin, cf, "sex"),
        "race": col(clin, cf, "race"),
        "stage": col(clin, cf, "stage"),
        "breslow": to_num(col(clin, cf, "breslow")),
        "ulceration": col(clin, cf, "ulceration"),
        "sample_type": col(clin, cf, "sample_type"),
        "tissue_site": col(clin, cf, "tissue_site"),
        "vital": col(clin, cf, "vital").map(
            lambda v: VITAL_MAP.get(str(v).strip().upper(), v) if pd.notna(v) else None),
        "dtd": to_num(col(clin, cf, "dtd")),
        "dtlf": to_num(col(clin, cf, "dtlf")),
    })

    # one row per subject, first row wins
    per_subject = work.drop_duplicates(subset="usubjid", keep="first").set_index("usubjid")

    if surv is not None:
        surv_small = pd.DataFrame({
            "smid": col(surv, sf, "smid").astype(str),
            "os": to_num(col(surv, sf, "os")),
            "os_time": to_num(col(surv, sf, "os_time")),
        })
        surv_by_subject = surv_small.merge(
            work[["smid", "usubjid"]], on="smid", how="inner"
        ).drop_duplicates(subset="usubjid", keep="first").set_index("usubjid")
    else:
        surv_by_subject = pd.DataFrame(columns=["os", "os_time"])

    if os.path.exists(args.db):
        os.remove(args.db)
    con = sqlite3.connect(args.db)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(open(args.schema, encoding="utf-8").read())

    def rows(frame, cols):
        return [tuple(None if pd.isna(v) else v for v in r)
                for r in frame[cols].itertuples(index=False, name=None)]

    dm = per_subject.reset_index()[["usubjid", "age", "sex", "race"]]
    con.executemany("INSERT INTO dm VALUES (?,?,?,?)", rows(dm, dm.columns.tolist()))

    sm = work[["smid", "usubjid", "sample_type", "tissue_site"]].drop_duplicates(subset="smid")
    con.executemany("INSERT INTO sm VALUES (?,?,?,?)", rows(sm, sm.columns.tolist()))

    tu = per_subject.reset_index()[["usubjid", "stage", "breslow", "ulceration"]]
    con.executemany("INSERT INTO tu VALUES (?,?,?,?)", rows(tu, tu.columns.tolist()))

    ds = per_subject.reset_index()[["usubjid", "vital", "dtd", "dtlf"]].copy()
    ds = ds.join(surv_by_subject[["os", "os_time"]], on="usubjid")
    con.executemany("INSERT INTO ds VALUES (?,?,?,?,?,?)", rows(ds, ds.columns.tolist()))

    if tme is not None:
        t = tme.reset_index()
        t.columns = ["smid"] + t.columns[1:].tolist()
        for wanted, alts in [("immune", ["immune"]), ("stromal", ["stromal", "stroma"]),
                             ("cluster", ["cluster"]), ("grp", ["group", "tme", "grp"])]:
            hit = next((a for a in alts if a in t.columns), None)
            t[wanted] = t[hit] if hit else None
        t = t[["smid", "immune", "stromal", "cluster", "grp"]]
        t["smid"] = t["smid"].astype(str)
        known = set(sm["smid"])
        kept = t[t["smid"].isin(known)]
        dropped = len(t) - len(kept)
        if dropped:
            print(f"   {dropped} result rows have no matching sample and were not loaded, "
                  "check REF002 would report them if foreign keys were off")
        con.executemany("INSERT INTO tme VALUES (?,?,?,?,?)", rows(kept, kept.columns.tolist()))

    con.commit()
    for table in ("dm", "sm", "tu", "ds", "tme"):
        n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {n} rows")
    con.close()
    print("done:", args.db)


if __name__ == "__main__":
    sys.exit(main())
