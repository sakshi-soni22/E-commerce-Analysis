"""
Run the whole project end-to-end with one command:

    python run_pipeline.py

generate data -> clean -> build SQLite warehouse -> run SQL -> analysis & charts
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    ("Generating synthetic raw data", "generate_data.py"),
    ("Cleaning data", "clean_data.py"),
    ("Building SQLite warehouse", "build_warehouse.py"),
    ("Running SQL analysis queries", "run_sql.py"),
    ("Running analysis, tests and charts", "analysis.py"),
]

for i, (label, script) in enumerate(STEPS, 1):
    print(f"\n[{i}/{len(STEPS)}] {label} ...")
    subprocess.run([sys.executable, str(ROOT / "src" / script)], cwd=ROOT / "src", check=True,
                   stdout=subprocess.DEVNULL if script == "run_sql.py" else None)
print("\nDone. Open reports/business_report.md and reports/figures/")
