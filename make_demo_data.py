"""Synthetic cohort in the shape of the real files, with defects planted on purpose.

python make_demo_data.py --out demo_data
"""

import argparse
import os

import numpy as np
import pandas as pd

N = 60
STAGES = ["Stage I", "Stage IIA", "Stage IIIB", "Stage IV", ""]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="demo_data")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    os.makedirs(args.out, exist_ok=True)

    patients = [f"TCGA-AA-{1000 + i}" for i in range(N)]
    rows = []
    for i, p in enumerate(patients):
        dead = i % 3 == 0
        rows.append({
            "sampleID": p + "-01",
            "_PATIENT": p,
            "age_at_initial_pathologic_diagnosis": int(rng.integers(25, 85)),
            "gender": "MALE" if i % 2 else "FEMALE",
            "race": "WHITE",
            "pathologic_stage": STAGES[i % len(STAGES)],
            "breslow_depth_value": round(float(rng.uniform(0.5, 12)), 1),
            "melanoma_ulceration_indicator": "YES" if i % 4 else "NO",
            "sample_type": "Primary Tumor",
            "submitted_tumor_site": "Skin",
            "vital_status": "Dead" if dead else "Alive",
            "days_to_death": int(rng.integers(100, 3000)) if dead else np.nan,
            "days_to_last_followup": int(rng.integers(50, 2500)),
        })
    clin = pd.DataFrame(rows)

    planted = 0

    def plant(row, col, value):
        nonlocal planted
        clin.loc[row, col] = value
        planted += 1

    plant(0, "gender", None)                                   # MISS001
    plant(1, "age_at_initial_pathologic_diagnosis", None)      # MISS002
    plant(2, "vital_status", None)                             # MISS003
    clin.loc[3, "vital_status"] = "Dead"
    plant(3, "days_to_death", -5)                              # DATE001
    clin.loc[4, "vital_status"] = "Dead"
    plant(4, "days_to_death", None)                            # DATE003
    clin.loc[5, "vital_status"] = "Alive"
    plant(5, "days_to_death", 400)                             # DATE004
    plant(6, "age_at_initial_pathologic_diagnosis", 150)       # RANGE001
    plant(7, "gender", "M")                                    # CT001
    plant(8, "vital_status", "Unknown")                        # CT002
    plant(9, "pathologic_stage", "Stage V")                    # CT003
    plant(10, "breslow_depth_value", 250)                      # RANGE002
    clin.loc[11, "vital_status"] = "Dead"
    clin.loc[11, "days_to_death"] = 100
    plant(11, "days_to_last_followup", 900)                    # DATE005

    # second sample of the same type                                  DUP001
    extra = clin.loc[[12]].copy()
    extra["sampleID"] = patients[12] + "-06"
    clin = pd.concat([clin, extra], ignore_index=True)
    planted += 1

    clin.to_csv(os.path.join(args.out, "SKCM_clinicalMatrix"), sep="\t", index=False)

    surv = pd.DataFrame({
        "sample": clin["sampleID"],
        "OS": [1 if v == "Dead" else 0 for v in clin["vital_status"].fillna("Alive")],
        "OS.time": [int(d) if pd.notna(d) else int(f)
                    for d, f in zip(clin["days_to_death"], clin["days_to_last_followup"])],
    })
    surv.loc[20, "OS"] = 1 - surv.loc[20, "OS"]                # CONS001
    surv.loc[21, "OS.time"] = 0                                # CONS002
    surv.loc[22, "OS.time"] = 20000                            # RANGE003
    planted += 3
    surv.to_csv(os.path.join(args.out, "SKCM_survival.txt"), sep="\t", index=False)

    tme = pd.DataFrame({
        "sample": clin["sampleID"],
        "immune": rng.normal(0, 1, len(clin)).round(4),
        "stromal": rng.normal(0, 1, len(clin)).round(4),
        "cluster": rng.integers(1, 5, len(clin)),
        "group": [["Low", "Intermediate", "High", "Very high"][i % 4]
                  for i in range(len(clin))],
    }).set_index("sample")
    tme.iloc[0, tme.columns.get_loc("group")] = "Unknown"      # CT004
    planted += 1
    tme.to_csv(os.path.join(args.out, "skcm_tme_subtypes.csv"))

    print(f"written to {args.out}: {len(clin)} samples, {N} subjects, "
          f"{planted} defects planted")


if __name__ == "__main__":
    main()
