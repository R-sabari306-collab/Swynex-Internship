"""Validate the CSV inputs, simulate the controller and write the results."""
import csv, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ["case_id", "reset", "enable", "input_a", "input_b", "expected_output"]

def load(path):
    """Return rows, or raise ValueError. Nothing is filled in or corrected."""
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError("header does not match the data dictionary")
        rows = list(reader)
    if not rows:
        raise ValueError("file has no data rows")
    for row in rows:
        if not row["case_id"]:
            raise ValueError("missing case_id")
        for k in FIELDS[1:]:
            if row[k] in ("", None):
                raise ValueError(f"{row['case_id']}: missing value for {k}")
            if row[k] not in ("0", "1"):
                raise ValueError(f"{row['case_id']}: {k}={row[k]} is not 0 or 1")
    return rows

def sh(cmd):
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr

def write(name, header, rows):
    with open(ROOT / "output" / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

def main():
    (ROOT / "output").mkdir(exist_ok=True)
    rows = load(ROOT / "input/practice-data.csv")
    combos = {tuple(r[k] for k in FIELDS[1:5]) for r in rows}
    if len(rows) != 16 or len(combos) != 16:
        sys.exit("practice data must cover all 16 input combinations once")
    (ROOT / "output/vectors.txt").write_text(
        "".join(" ".join(r[k] for k in FIELDS) + "\n" for r in rows))
    code, log = sh(["iverilog", "-g2012", "-Wall", "-o", "output/sim.vvp",
                    "src/controller.v", "tb/tb_controller.v"])
    if code:
        sys.exit(log)
    code, log = sh(["vvp", "output/sim.vvp", "+VEC=output/vectors.txt"])
    (ROOT / "output/simulation.log").write_text(log)
    print(log)
    sim = [l.split()[1:] for l in log.splitlines() if l.startswith("ROW ")]
    write("truth_table.csv", FIELDS[:5] + ["expected_output", "observed_output", "pass_fail"], sim)

    passed = sum(r[-1] == "PASS" for r in sim)
    ok = code == 0 and passed == 16
    results = [["T01", "Normal input (16 practice rows and 5 timing checks)",
                "16/16 rows match; 0 failures", f"{passed}/16 rows match; exit code {code}",
                "PASS" if ok else "FAIL", "output/simulation.log"]]
    for tid, title, file, expected in [
            ("T02", "Missing or empty input", "tests/missing_input.csv", "missing value for input_a"),
            ("T03", "Constraint violation (reset=2)", "tests/constraint_violation.csv", "reset=2 is not 0 or 1")]:
        try:
            load(ROOT / file); observed = "accepted"
        except ValueError as err:
            observed = f"rejected: {err}"
        log_name = f"output/{tid}.log"
        (ROOT / log_name).write_text(f"input: {file}\n{observed}\n")
        good = observed.startswith("rejected") and expected in observed
        results.append([tid, title, f"rejected: {expected}", observed,
                        "PASS" if good else "FAIL", log_name])
    write("validation-results.csv",
          ["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"], results)
    for r in results:
        print(" | ".join(r))
    (ROOT / "output/sim.vvp").unlink()
    sys.exit(0 if all(r[4] == "PASS" for r in results) else 1)

if __name__ == "__main__":
    main()
