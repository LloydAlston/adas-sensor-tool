import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


def build_dataframe(runs: list) -> pd.DataFrame:
    rows = []
    for r in runs:
        rows.append({
            "run_id":          r["run_id"],
            "function":        r["function"],
            "priority":        r["priority"],
            "weather":         r["weather"],
            "overall_pass":    int(r["overall_pass"]),
            "ego_speed":       r["ego_speed_mean"],
            "min_ttc_s":       r["min_ttc_s"],
            "max_lateral_dev": r["max_lateral_dev_m"],
            "min_conf":        r["min_sensor_conf"],
            "mean_conf":       r["mean_sensor_conf"],
            "decel_ms2":       r["decel_ms2"],
            "duration_s":      r["duration_s"],
            "n_sensors":       len(r["sensors"]),
        })
    return pd.DataFrame(rows)


def rule_flags(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["flag_low_conf"]  = df["min_conf"]        < 0.52
    df["flag_high_ttc"]  = df["min_ttc_s"]       > 4.5
    df["flag_low_decel"] = df["decel_ms2"]        < 3.0
    df["flag_lat_dev"]   = df["max_lateral_dev"]  > 0.30
    df["n_flags"] = (
        df["flag_low_conf"].astype(int) +
        df["flag_high_ttc"].astype(int) +
        df["flag_low_decel"].astype(int) +
        df["flag_lat_dev"].astype(int)
    )
    return df


def ml_flags(df: pd.DataFrame) -> pd.DataFrame:
    df     = df.copy()
    feats  = ["ego_speed", "min_ttc_s", "max_lateral_dev",
              "min_conf", "mean_conf", "decel_ms2",
              "duration_s", "n_sensors"]
    X      = df[feats].fillna(0).values
    scaler = StandardScaler()
    X_sc   = scaler.fit_transform(X)

    iso = IsolationForest(
        n_estimators=200,
        contamination=0.12,
        random_state=42
    )
    iso.fit(X_sc)

    df["anomaly_score"] = -iso.score_samples(X_sc)
    df["ml_anomaly"]    = iso.predict(X_sc) == -1
    return df


def analyse(runs: list) -> pd.DataFrame:
    df = build_dataframe(runs)
    df = rule_flags(df)
    df = ml_flags(df)
    df["any_anomaly"] = df["ml_anomaly"] | (df["n_flags"] > 0)

    print(f"Runs       : {len(df)}")
    print(f"Failed     : {int((df['overall_pass'] == 0).sum())}")
    print(f"Rule flags : {int((df['n_flags'] > 0).sum())}")
    print(f"ML anomaly : {int(df['ml_anomaly'].sum())}")
    print(f"Any anomaly: {int(df['any_anomaly'].sum())}")
    return df


def summarise(df: pd.DataFrame) -> dict:
    by_fn = []
    for fn, grp in df.groupby("function"):
        by_fn.append({
            "function":  fn,
            "total":     len(grp),
            "passed":    int(grp["overall_pass"].sum()),
            "failed":    int((grp["overall_pass"] == 0).sum()),
            "pass_rate": round(grp["overall_pass"].mean() * 100, 1),
            "anomalies": int(grp["any_anomaly"].sum()),
        })

    by_weather = []
    for w, grp in df.groupby("weather"):
        by_weather.append({
            "weather":   w,
            "total":     len(grp),
            "passed":    int(grp["overall_pass"].sum()),
            "pass_rate": round(grp["overall_pass"].mean() * 100, 1),
        })

    anomalies = []
    for _, row in df[df["any_anomaly"]].iterrows():
        reasons = []
        if row["ml_anomaly"]:
            reasons.append(
                f"ML outlier (score {row['anomaly_score']:.3f})"
            )
        if row["flag_low_conf"]:
            reasons.append("low sensor confidence")
        if row["flag_high_ttc"]:
            reasons.append("TTC above threshold")
        if row["flag_low_decel"]:
            reasons.append("low deceleration")
        if row["flag_lat_dev"]:
            reasons.append("lane deviation exceeded")
        anomalies.append({
            "run_id":        row["run_id"],
            "function":      row["function"],
            "priority":      row["priority"],
            "weather":       row["weather"],
            "pass":          bool(row["overall_pass"]),
            "anomaly_score": round(float(row["anomaly_score"]), 4),
            "reasons":       reasons,
        })

    anomalies.sort(key=lambda x: -x["anomaly_score"])

    return {
        "total_runs":   len(df),
        "passed":       int(df["overall_pass"].sum()),
        "failed":       int((df["overall_pass"] == 0).sum()),
        "pass_rate":    round(df["overall_pass"].mean() * 100, 1),
        "ml_anomalies": int(df["ml_anomaly"].sum()),
        "any_anomalies":int(df["any_anomaly"].sum()),
        "mean_conf":    round(float(df["mean_conf"].mean()), 3),
        "mean_ttc":     round(float(df["min_ttc_s"].mean()), 3),
        "by_function":  by_fn,
        "by_weather":   by_weather,
        "anomalies":    anomalies,
    }
