# Simulation results

The following outputs were recorded in EDA Playground using Icarus Verilog 12.0 on 15 December 2026. They are excerpts from the actual simulator logs supplied by the project author, not predicted output.

## Manual verification (EDA Playground)

| Fault | Checks | Passed | Failed | Expected outcome |
|---|---:|---:|---:|---|
| 0: Normal RAM | 640 | 640 | 0 | Pass |
| 1: Address aliasing | 640 | 384 | 256 | Fault detected |
| 2: Write disabled | 640 | 0 | 640 | Fault detected |
| 3: LSB corruption | 640 | 0 | 640 | Fault detected |

### Fault 0 — Normal RAM

```text
SUMMARY checks=640 failures=0
testbench.sv:38: $finish called at 10246000 (1ps)
```
[Full supplied simulation log](evidence/baseline_manual.txt)

### Fault 1 — Address aliasing

```text
FAIL addr=0 expected=00 actual=80 parity=0
FAIL addr=1 expected=01 actual=81 parity=0
FAIL addr=2 expected=02 actual=82 parity=0
SUMMARY checks=640 failures=256
FATAL: testbench.sv:37: Verification failed
       Time: 10246000  Scope: tb
Exit code expected: 0, received: 1
```
[Full supplied simulation log](evidence/fault1_manual.txt)

### Fault 2 — Write disabled

```text
FAIL addr=0 expected=00 actual=xx parity=x
FAIL addr=1 expected=01 actual=xx parity=x
FAIL addr=2 expected=02 actual=xx parity=x
SUMMARY checks=640 failures=640
FATAL: testbench.sv:37: Verification failed
       Time: 10246000  Scope: tb
Exit code expected: 0, received: 1
```
[Full supplied simulation log](evidence/fault2_manual.txt)

### Fault 3 — LSB read corruption

```text
FAIL addr=253 expected=fd actual=fc parity=0
FAIL addr=254 expected=fe actual=ff parity=0
FAIL addr=255 expected=04 actual=05 parity=0
SUMMARY checks=640 failures=640
FATAL: testbench.sv:37: Verification failed
       Time: 10246000  Scope: tb
Exit code expected: 0, received: 1
```
[Original supplied log excerpt](evidence/fault3_manual_excerpt.txt)

## Automated regression (Google Colab)

![Regression results chart](evidence/regression_analysis.svg)

The graph is recreated from the observed regression summary. Three runs per configuration produced 7,680 checks overall, including 1,920 successful checks of the normal RAM. All nine deliberately faulty runs were detected. This is not a claim of complete functional coverage.

- [All 12 reported regression results (CSV)](evidence/reported_regression_summary.csv)
- [Reported automated fault diagnosis (CSV)](evidence/reported_fault_diagnosis.csv)
- [Interactive EDA Playground simulation and waveform viewer](https://edaplayground.com/x/NpR3) (subject to saved visibility)

## Waveforms

The baseline EPWave screenshot showed the clock, write enable, read enable, memory address, input data, output data and parity error. The output was initially unknown, as expected before the first read; parity error resolved low after valid data was read. To regenerate the waveform, run the baseline testbench with FAULT=0, enable **Open EPWave after run**, and select the DUT signals. Running `python3 regression.py` locally also produces VCD files.

The original waveform screenshot and full Colab output files are not yet included. The CSVs are transcribed from the reported Colab output, and only a supplied excerpt is available for manual fault 3.
