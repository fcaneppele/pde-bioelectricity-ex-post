"""Reproduce every result of the article from the files in this repository.

    python run_all.py

Steps (each must succeed):
  1. code/build_stage2_data.py   rebuild data/*.csv from the extracted chart values and EPE workbooks
  2. code/reproduce_metrics.py   compute all statistics -> code/output/metrics_output.txt and *.csv
  3. code/reproduce_metrics.py --legacy
                                 reproduce the earlier single-edition (PDE 2027) analysis and check it is
                                 byte-identical to legacy_v2/metrics_output.txt
  4. code/make_tables.py         LaTeX tables -> output/tables/
  5. code/make_figures.py        Figures 1-4 (PDF, 300-dpi PNG, 1000-dpi TIFF) -> figures/
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    ["code/build_stage2_data.py"],
    ["code/reproduce_metrics.py"],
    ["code/reproduce_metrics.py", "--legacy"],
    ["code/make_tables.py"],
    ["code/make_figures.py"],
]


def main():
    for step in STEPS:
        print(f"\n=== python {' '.join(step)}", flush=True)
        r = subprocess.run([sys.executable, *step], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        out = (r.stdout or "").strip().splitlines()
        tail = out[-3:] if len(out) > 3 else out
        for line in tail:
            print("   ", line)
        if r.stderr.strip():
            for line in r.stderr.strip().splitlines()[-3:]:
                print("   ", line)
        if r.returncode != 0:
            print(f"FAILED: {' '.join(step)} (exit {r.returncode})")
            sys.exit(r.returncode)
    print("\nAll steps completed. Main results: code/output/metrics_output.txt")


if __name__ == "__main__":
    main()
