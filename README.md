# Memory RTL Design and Automated Functional Verification

A final-year ECE learning project by Arfa Khanam. A 256 × 8-bit synchronous RAM with stored even parity is verified using SystemVerilog immediate assertions, a reference scoreboard, directed and randomized tests, and Python regression and log diagnosis.

## Results

**7,680 read checks · 12/12 expected regression outcomes · 3/3 injected fault types detected**

| Configuration | Checks | Passed | Failed | Outcome |
|---|---:|---:|---:|---|
| Normal RAM | 1,920 | 1,920 | 0 | Baseline passed |
| Address aliasing | 1,920 | 1,152 | 768 | Detected |
| Write disabled | 1,920 | 0 | 1,920 | Detected |
| Read data corruption | 1,920 | 0 | 1,920 | Detected |
| Total | 7,680 | 3,072 | 4,608 | 12/12 expected outcomes |

![Regression results](evidence/regression_analysis.svg)

Results were obtained in Google Colab with Icarus Verilog 12.0 using seeds 42, 123 and 2026. A successful regression means the baseline passes or the injected defect is detected, not that the faulty hardware passes. The fault detection rate is for the three selected mutations only; it is not functional coverage.


## Actual simulator output

[View all simulation results, error logs and regression evidence](SIMULATION_RESULTS.md)

| Experiment | Actual Icarus Verilog output | Original log |
|---|---|---|
| Fault 0 — Normal RAM | `SUMMARY checks=640 failures=0` | [Open log](evidence/baseline_manual.txt) |
| Fault 1 — Address aliasing | `SUMMARY checks=640 failures=256` | [Open log](evidence/fault1_manual.txt) |
| Fault 2 — Write disabled | `SUMMARY checks=640 failures=640` | [Open log](evidence/fault2_manual.txt) |
| Fault 3 — LSB read corruption | `SUMMARY checks=640 failures=640` | [Log excerpt](evidence/fault3_manual_excerpt.txt) |

- [Regression results — 12 simulations](evidence/reported_regression_summary.csv)
- [Automated fault diagnosis results](evidence/reported_fault_diagnosis.csv)

## Architecture

```mermaid
flowchart TD
    A[Python regression runner] --> B[SystemVerilog testbench]
    B --> C[RAM RTL and stored parity]
    B --> D[Reference memory scoreboard]
    C --> E[Immediate assertion: compare data and parity]
    D --> E
    E --> F[Logs and VCD waveforms]
    F --> G[Python rule-based diagnosis and results plots]
```

- Memory: 256 addresses × 8 data bits (256 bytes), plus one parity bit per word.
- Synchronous reads and writes on the rising clock edge, with independent read/write enable signals.
- Test plan: initialize 256 locations, check all 256, perform 128 random overwrites and readbacks, then recheck 256 locations (640 read checks per run).
- The scoreboard uses an independent expected-data array; case equality catches unknown values.

## Fault injection and diagnosis

| FAULT | Mutation | Observed pattern |
|---:|---|---|
| 0 | Normal operation | No failures |
| 1 | Address bit 7 ignored | Addresses 0 and 128 alias; 256 failed checks per reported run |
| 2 | Write operation disabled | Uninitialized read data (`xx`); 640 failed checks |
| 3 | Read data bit 0 inverted | LSB mismatch; 640 failed checks |

The diagnostic rules examine actual log values, not the fault ID. They identified the expected patterns in all 12 reported runs, but the rules are heuristic and are not a general-purpose root-cause classifier. Stored parity checks data in memory; it does not necessarily detect wrong-address reads or a bit flipped downstream of the parity check. The scoreboard catches both.

## Reproduce the experiments

Requirements: Python 3 and Icarus Verilog (`iverilog`, `vvp`). For plots, install the Python packages in `requirements.txt`.

```bash
# Ubuntu, WSL or Colab terminal
sudo apt-get install -y iverilog
python3 regression.py
python3 diagnose.py
python3 -m pip install -r requirements.txt
python3 plot_results.py
```

In Google Colab, use `!apt-get install -y iverilog` and prefix shell commands with `!`. Run from the directory containing the source files. Fresh logs, waveforms and CSVs will be generated in `results/`.

### Online simulation

[EDA Playground experiment](https://edaplayground.com/x/NpR3) (access depends on saved visibility and configuration). Alternatively paste `ram.sv` into Design and `tb.sv` into Testbench, select Icarus Verilog and `-g2012`, and run with `FAULT=0`. Change the testbench parameter to 1, 2 or 3 for the mutation experiments; restore it to 0 afterward.

Baseline waveforms can be viewed using EPWave or GTKWave after running the simulation.

## Repository contents

| File | Purpose |
|---|---|
| `ram.sv` | Memory RTL and selectable mutations |
| `tb.sv` | Directed/random testbench and scoreboard |
| `regression.py` | Automated compilation and 12 simulation runs |
| `diagnose.py` | Rule-based diagnostic report |
| `plot_results.py` | Regression plot |
| `evidence/` | User-provided simulation evidence and transcribed result tables |

The CSVs in `evidence/` are transcriptions of the Colab tables shared by the project author, not the original downloaded CSVs. Manual baseline and fault 1/2 logs are supplied; fault 3 is an excerpt. Replace the transcribed tables with the original Colab CSVs and add original regression logs if available. The SVG chart is regenerated from the reported regression results. Original screenshots are not included; the waveform can be regenerated using the simulator.

## Scope and limitations

Educational behavioral RAM, not a transistor-level SRAM or a DRAM controller.

No UVM, SPICE, synthesis, LLM integration or simultaneous read/write verification is claimed. Diagnostic rules were evaluated on selected injected faults. AI assistance was used to draft code and documentation; the project author ran the HDL and Colab experiments.
