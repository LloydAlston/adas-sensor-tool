import json
import random
import numpy as np
from pathlib import Path
from test_catalog import TEST_CATALOG

random.seed(42)
np.random.seed(42)


def simulate_run(tc: dict, run_id: int) -> dict:
    duration_s    = random.uniform(8.0, 25.0)
    t             = np.linspace(0, duration_s, int(duration_s * 100))
    ego_speed_kph = tc["ego_speed_kph"]

    # Ego speed signal with small noise
    ego_speed = np.clip(
        ego_speed_kph + np.random.normal(0, 1.5, len(t)),
        0, 180
    )

    # TTC ramps down toward a critical event then recovers
    event_t  = duration_s * 0.55
    ttc      = np.clip(
        5.0 - 3.0 * np.exp(-0.5 * ((t - event_t) ** 2))
        + np.random.normal(0, 0.1, len(t)),
        0.5, 10.0
    )

    # Lateral deviation — sinusoidal drift plus noise
    lat_dev = (
        0.05 * np.sin(2 * np.pi * 0.3 * t)
        + np.random.normal(0, 0.02, len(t))
    )

    # Sensor confidence drops in bad weather
    weather      = tc["weather"]
    conf_penalty = {
        "heavy_rain": 0.22,
        "rain":       0.10,
        "fog":        0.20,
        "snow":       0.25
    }.get(weather, 0)
    base_conf = max(0.45, 0.92 - conf_penalty)

    sensor_confidence = {
        s: round(float(np.clip(
            base_conf + random.uniform(-0.08, 0.05), 0.4, 1.0
        )), 3)
        for s in tc["sensors"]
    }

    # Measured values
    min_ttc       = round(float(ttc.min()), 3)
    max_lat       = round(float(np.abs(lat_dev).max()), 4)
    min_conf      = round(min(sensor_confidence.values()), 3)
    decel         = round(float(np.clip(
        random.uniform(4.0, 9.0), 0, 12
    )), 3)
    headway       = round(random.uniform(1.2, 2.5), 3)
    reaction      = round(random.uniform(0.3, 0.8), 3)
    det_range     = round(random.uniform(5.0, 12.0), 2)
    fp_rate       = round(random.uniform(0.005, 0.04), 4)
    recog_dist    = round(random.uniform(45.0, 80.0), 1)
    accuracy      = round(random.uniform(88.0, 99.0), 1)
    speed_error   = round(random.uniform(0.5, 3.5), 2)

    # Check each criterion
    criteria      = tc["pass_criteria"]
    verdict       = {}

    if "max_ttc_s" in criteria:
        verdict["max_ttc_s"] = {
            "measured":  min_ttc,
            "threshold": criteria["max_ttc_s"],
            "pass":      min_ttc <= criteria["max_ttc_s"]
        }
    if "min_decel_ms2" in criteria:
        verdict["min_decel_ms2"] = {
            "measured":  decel,
            "threshold": criteria["min_decel_ms2"],
            "pass":      decel >= criteria["min_decel_ms2"]
        }
    if "max_headway_s" in criteria:
        verdict["max_headway_s"] = {
            "measured":  headway,
            "threshold": criteria["max_headway_s"],
            "pass":      headway <= criteria["max_headway_s"]
        }
    if "max_speed_error_kph" in criteria:
        verdict["max_speed_error_kph"] = {
            "measured":  speed_error,
            "threshold": criteria["max_speed_error_kph"],
            "pass":      speed_error <= criteria["max_speed_error_kph"]
        }
    if "max_reaction_s" in criteria:
        verdict["max_reaction_s"] = {
            "measured":  reaction,
            "threshold": criteria["max_reaction_s"],
            "pass":      reaction <= criteria["max_reaction_s"]
        }
    if "max_lateral_dev_m" in criteria:
        verdict["max_lateral_dev_m"] = {
            "measured":  max_lat,
            "threshold": criteria["max_lateral_dev_m"],
            "pass":      max_lat <= criteria["max_lateral_dev_m"]
        }
    if "min_confidence" in criteria:
        verdict["min_confidence"] = {
            "measured":  min_conf,
            "threshold": criteria["min_confidence"],
            "pass":      min_conf >= criteria["min_confidence"]
        }
    if "min_detection_range_m" in criteria:
        verdict["min_detection_range_m"] = {
            "measured":  det_range,
            "threshold": criteria["min_detection_range_m"],
            "pass":      det_range >= criteria["min_detection_range_m"]
        }
    if "max_false_positive_rate" in criteria:
        verdict["max_false_positive_rate"] = {
            "measured":  fp_rate,
            "threshold": criteria["max_false_positive_rate"],
            "pass":      fp_rate <= criteria["max_false_positive_rate"]
        }
    if "min_recognition_distance_m" in criteria:
        verdict["min_recognition_distance_m"] = {
            "measured":  recog_dist,
            "threshold": criteria["min_recognition_distance_m"],
            "pass":      recog_dist >= criteria["min_recognition_distance_m"]
        }
    if "min_accuracy_pct" in criteria:
        verdict["min_accuracy_pct"] = {
            "measured":  accuracy,
            "threshold": criteria["min_accuracy_pct"],
            "pass":      accuracy >= criteria["min_accuracy_pct"]
        }

    overall_pass = all(v["pass"] for v in verdict.values())

    return {
        "run_id":            f"{tc['id']}_R{run_id:02d}",
        "test_case_id":      tc["id"],
        "function":          tc["function"],
        "description":       tc["description"],
        "priority":          tc["priority"],
        "weather":           weather,
        "sensors":           tc["sensors"],
        "duration_s":        round(duration_s, 2),
        "ego_speed_mean":    round(float(ego_speed.mean()), 2),
        "min_ttc_s":         min_ttc,
        "max_lateral_dev_m": max_lat,
        "min_sensor_conf":   min_conf,
        "mean_sensor_conf":  round(float(
            np.mean(list(sensor_confidence.values()))
        ), 3),
        "decel_ms2":         decel,
        "sensor_confidence": sensor_confidence,
        "verdict":           verdict,
        "overall_pass":      overall_pass,
    }


def generate_measurements(runs_per_case: int = 5) -> list:
    Path("data/measurements").mkdir(parents=True, exist_ok=True)
    all_runs = []

    for tc in TEST_CATALOG:
        for r in range(1, runs_per_case + 1):
            run   = simulate_run(tc, r)
            fpath = Path("data/measurements") / f"{run['run_id']}.json"
            fpath.write_text(json.dumps(run, indent=2))
            all_runs.append(run)

    passed = sum(1 for r in all_runs if r["overall_pass"])
    failed = len(all_runs) - passed
    print(f"Generated  : {len(all_runs)} runs")
    print(f"Passed     : {passed}")
    print(f"Failed     : {failed}")
    return all_runs


if __name__ == "__main__":
    generate_measurements()
