"""Rule-based log diagnosis; no LLM or fault-number lookup."""
import re
import csv
from collections import Counter
from pathlib import Path


def analyze_log(log):
    errors = re.findall(r"FAIL addr=(\d+) expected=(\w+) actual=(\w+) parity=(\w+)", log)
    if not errors:
        return "No failures found"
    if all("x" in e[2].lower() for e in errors):
        return "Possible write failure or uninitialized memory"
    differences = []
    for _, expected, actual, _ in errors:
        try:
            differences.append(int(expected, 16) ^ int(actual, 16))
        except ValueError:
            continue
    if differences:
        mask, count = Counter(differences).most_common(1)[0]
        if mask == 1 and count == len(errors):
            return "Consistent LSB data corruption"
        if mask == 128:
            return "Possible address aliasing or MSB error"
    return "Unknown fault - further debugging required"


def main():
    out = Path(__file__).resolve().parent / "results"
    rows = []
    for file in sorted(out.glob("*.log")):
        log = file.read_text()
        summary = re.search(r"SUMMARY checks=(\d+) failures=(\d+)", log)
        if not summary:
            continue
        checks, failures = map(int, summary.groups())
        diagnosis = analyze_log(log)
        if failures and diagnosis == "No failures found":
            diagnosis = "Missing failure details - further debugging required"
        rows.append([file.stem, checks, failures, diagnosis])
    if not rows:
        raise SystemExit("Run regression.py first to generate simulation logs.")
    with (out / "fault_diagnosis.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Simulation", "Checks", "Failures", "Diagnosis"])
        writer.writerows(rows)
    for row in rows:
        print(*row, sep=" | ")


if __name__ == "__main__":
    main()
