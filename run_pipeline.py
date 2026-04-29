import json
import time
from pathlib import Path
from datetime import datetime

from test_catalog          import TEST_CATALOG
from generate_measurements import generate_measurements
from analyse_results       import analyse, summarise


def run():
    print("\n" + "=" * 45)
    print("  ADAS SENSOR VALIDATION PIPELINE")
    print(f"  {datetime.now().strftime('%Y-%m-%d  %H:%M:%S')}")
    print("=" * 45 + "\n")

    t0 = time.time()

    print("Step 1/3  Generating sensor measurements ...")
    runs = generate_measurements(runs_per_case=5)

    print("\nStep 2/3  Analysing results ...")
    df      = analyse(runs)
    summary = summarise(df)

    print("\nStep 3/3  Saving results ...")
    Path("output").mkdir(exist_ok=True)

    summary["generated_at"] = datetime.now().isoformat()
    summary["elapsed_s"]    = round(time.time() - t0, 2)
    summary["catalog"]      = {
        "total": len(TEST_CATALOG),
        "functions": list(set(tc["function"]
                              for tc in TEST_CATALOG)),
        "priorities": {
            "P1": sum(1 for tc in TEST_CATALOG
                      if tc["priority"] == "P1"),
            "P2": sum(1 for tc in TEST_CATALOG
                      if tc["priority"] == "P2"),
            "P3": sum(1 for tc in TEST_CATALOG
                      if tc["priority"] == "P3"),
        }
    }

    out = Path("output/results.json")
    out.write_text(json.dumps(summary, indent=2))
    print(f"          Saved → {out}")

    print("\n" + "=" * 45)
    print("  DONE")
    print("=" * 45)
    print(f"  Runs       : {summary['total_runs']}")
    print(f"  Passed     : {summary['passed']}")
    print(f"  Failed     : {summary['failed']}")
    print(f"  Pass rate  : {summary['pass_rate']}%")
    print(f"  ML anomaly : {summary['ml_anomalies']}")
    print(f"  Elapsed    : {summary['elapsed_s']}s")
    print(f"\n  Now run:")
    print(f"  python dashboard/server.py")
    print(f"  open http://localhost:5000\n")

    return summary


if __name__ == "__main__":
    run()
