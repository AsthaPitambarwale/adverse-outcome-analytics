"""Data functions for the ED dashboard. No Streamlit code here, so these can be tested on their own."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent
CANDIDATES = ["cleaned_ed_data.csv", "reduced_data.csv"]
REQUIRED = [
    "encounter_id", "arrival_hour", "arrival_day_of_week", "hospital_type", "age", "gender",
    "arrival_mode", "triage_level", "heart_rate_bpm", "sbp_mmhg", "respiratory_rate_rpm",
    "temperature_celsius", "spo2_pct", "gcs_total", "pain_score_nrs", "charlson_comorbidity_index",
    "prior_ed_visits_12mo", "ed_los_minutes", "adverse_outcome", "readmission_30d",
]
NUMERIC = [c for c in REQUIRED if c not in {"encounter_id", "arrival_day_of_week", "hospital_type",
                                             "gender", "arrival_mode"}]
AGE_BANDS = ["0–17", "18–39", "40–59", "60–74", "75+"]
HOUR_BANDS = ["Night 00–05", "Morning 06–11", "Afternoon 12–17", "Evening 18–23"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
VITALS = {
    "heart_rate_bpm": "Heart rate (bpm)",
    "sbp_mmhg": "Systolic BP (mmHg)",
    "respiratory_rate_rpm": "Respiratory rate (/min)",
    "temperature_celsius": "Temperature (°C)",
    "spo2_pct": "SpO₂ (%)",
    "gcs_total": "Glasgow Coma Scale",
    "pain_score_nrs": "Pain score (0–10)",
}


def find_data():
    for name in CANDIDATES:
        path = ROOT / name
        if path.exists():
            return path
    return None


def load(path):
    d = pd.read_csv(path, usecols=lambda c: c in REQUIRED)
    missing = sorted(set(REQUIRED) - set(d.columns))
    if missing:
        raise ValueError("Dataset is missing columns: " + ", ".join(missing))
    d["encounter_id"] = d["encounter_id"].astype(str)
    for c in NUMERIC:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.dropna(subset=["adverse_outcome", "age", "ed_los_minutes", "triage_level"]).copy()
    for c in ["gender", "hospital_type", "arrival_mode", "arrival_day_of_week"]:
        d[c] = d[c].astype(str).str.strip()
    d["age_group"] = pd.cut(d["age"], [-1, 17, 39, 59, 74, 200], labels=AGE_BANDS).astype(str)
    d["hour_band"] = pd.cut(d["arrival_hour"], [-1, 5, 11, 17, 23], labels=HOUR_BANDS).astype(str)
    d["los_hours"] = d["ed_los_minutes"] / 60
    d["outcome"] = np.where(d["adverse_outcome"] == 1, "Adverse outcome", "No adverse outcome")
    return d.reset_index(drop=True)


def apply_filters(d, hospitals, genders, ages, triages):
    m = (d["hospital_type"].isin(hospitals) & d["gender"].isin(genders)
         & d["age_group"].isin(ages) & d["triage_level"].isin(triages))
    return d.loc[m]


def kpis(d):
    return {
        "n": len(d),
        "adverse": d["adverse_outcome"].mean() * 100,
        "readmit": d["readmission_30d"].mean() * 100,
        "median_los": d["los_hours"].median(),
        "mean_age": d["age"].mean(),
    }


def triage_summary(d):
    g = (d.groupby("triage_level")
         .agg(encounters=("adverse_outcome", "size"), adverse=("adverse_outcome", "mean"),
              median_los=("los_hours", "median"))
         .reset_index())
    g["share"] = g["encounters"] / len(d) * 100
    g["adverse"] = g["adverse"] * 100
    return g


def summary_by(d, col):
    g = (d.groupby(col)
         .agg(encounters=("adverse_outcome", "size"), adverse=("adverse_outcome", "mean"),
              readmit=("readmission_30d", "mean"), median_los_h=("los_hours", "median"))
         .reset_index())
    g["adverse"] = (g["adverse"] * 100).round(1)
    g["readmit"] = (g["readmit"] * 100).round(1)
    g["median_los_h"] = g["median_los_h"].round(2)
    return g.sort_values("encounters", ascending=False)


def arrivals_matrix(d):
    days = [x for x in DAYS if x in set(d["arrival_day_of_week"])]
    return (pd.crosstab(d["hour_band"], d["arrival_day_of_week"])
            .reindex(index=HOUR_BANDS, columns=days, fill_value=0))


def hourly_counts(d):
    return d.groupby("arrival_hour").size().reindex(range(24), fill_value=0)


def percentile_profile(full, row):
    """Where this encounter sits among all encounters, 0 to 100 (higher = larger value)."""
    out = {}
    for col, label in VITALS.items():
        v = row[col]
        if pd.notna(v):
            out[label] = float((full[col] <= v).mean() * 100)
    return out


def describe(row):
    outcome = ("an adverse outcome was recorded" if row["adverse_outcome"] == 1
               else "no adverse outcome was recorded")
    readmit = ("was readmitted within 30 days" if row["readmission_30d"] == 1
               else "was not readmitted within 30 days")
    return (f"Triage level {int(row['triage_level'])}, {int(row['ed_los_minutes'])} minutes in the department. "
            f"Heart rate {row['heart_rate_bpm']:.0f} bpm, SpO₂ {row['spo2_pct']:.1f}%, "
            f"GCS {int(row['gcs_total'])}. In this record {outcome}, and the patient {readmit}.")
