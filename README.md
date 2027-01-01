# SWYNEX Task 1: Specify logic

Simulated digital controller. All data is synthetic/fictional practice data.

## Specification
`out_next = (NOT reset) AND enable AND input_a AND input_b`

| reset | enable | input_a | input_b | out after rising edge |
|:-:|:-:|:-:|:-:|:-:|
| 1 | X | X | X | 0 |
| 0 | 0 | X | X | 0 |
| 0 | 1 | 0 | X | 0 |
| 0 | 1 | 1 | 0 | 0 |
| 0 | 1 | 1 | 1 | 1 |

X means either value. The full 16-row table is in `output/truth_table.csv`.

## Clock and reset assumptions
These are my design decisions. The practice data defines no clock or timing.
- One clock; the output updates on the rising edge. Simulation period is 10 ns.
- Reset is synchronous, active-high and has priority over all other inputs.
- When enable is 0 the output is cleared to 0 (it does not hold its old value).
- The output is unknown until the first rising edge, so apply reset at start-up.
- Inputs change on the falling edge and are stable at the rising edge.

## Input rules
`reset`, `enable`, `input_a`, `input_b` and `expected_output` must be 0 or 1.
Missing or invalid values are rejected, never replaced.

## How to run
Needs Python 3 and Icarus Verilog (tested with Python 3.12.3 and Icarus 12.0).

    python3 run.py

## Workflow
1. `input/practice-data.csv` (original, unchanged)
2. `run.py` checks it and creates `output/vectors.txt`
3. `tb/tb_controller.v` applies each row to `src/controller.v`
4. Results go to `output/truth_table.csv`, `output/validation-results.csv` and logs

## Files
- `tests/`: synthetic missing and invalid inputs that I added
- `output/waveform.vcd`: waveform, viewable in GTKWave

## Limitations
- Simulation only: no synthesis, timing analysis, FPGA or ASIC testing.
- Setup/hold times, metastability and clock-domain crossing are not modelled.
- T02 and T03 test the CSV checker in `run.py`, not the Verilog hardware.
- `expected_output` comes from the supplied practice data.
