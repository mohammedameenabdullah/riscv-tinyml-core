# FPGA build for the PYNQ-Z2

`build.tcl` synthesises, places and routes either core for the PYNQ-Z2 (`xc7z020clg400-1`) and reports the maximum clock and resource use. It does not write a bitstream, and the design has not been run on a board.

## The wrapper

`rtl/top_kws.sv` holds one core with the KWS program and one recording preloaded. It runs the model once after reset and shows the answer on the LEDs.

| Pin | Meaning |
|---|---|
| `led[3:0]` | predicted word, 0 to 11 in binary ("Yes" is 9) |
| `led4_g` | done |
| `led5_r` | error: illegal instruction |
| `btn0` | reset, runs the model again |

## Building

Run these from the top of the repository, in a path without spaces. The first two commands download the recording and write the data-memory image.

```bash
python single_cycle/kws/ref/fetch_eembc.py
python fpga/make_mem.py
vivado -mode batch -source fpga/build.tcl -tclargs pipelined
vivado -mode batch -source fpga/build.tcl -tclargs single_cycle
```

Reports go to `fpga/out/<core>/`; start with `summary.txt`. The pipelined core takes about 7 minutes on a laptop and the single-cycle core about 25. We used Vivado 2026.1, which needs a licence file to start; AMD's free Basic tier covers this chip.

To try the wrapper in Icarus first (several minutes per core):

```bash
python fpga/sim/run_sim.py
```

## Results

| | Single-cycle | Pipelined |
|---|---:|---:|
| Worst slack at 10 ns | −14.700 ns | −6.873 ns |
| Maximum clock, 1 / (10 ns − slack) | 40.49 MHz | 59.27 MHz |
| LUTs (of 53,200) | 11,061 | 1,784 |
| Flip-flops (of 106,400) | 42 | 621 |
| Block RAM tiles (of 140) | 0 | 24 |
| DSP slices (of 220) | 4 | 4 |

The builds are constrained to 100 MHz, which neither core meets, so the maximum clock is an estimate from the slack. Before running on the board, `CLK_DIVIDE` in `top_kws.sv` has to be raised from 10: 18 gives 55.6 MHz for the pipelined core and 30 gives 33.3 MHz for the single-cycle core.

Adding `dsp` after the core name builds `DOT4.S8`'s multipliers from DSP slices. It saves about 300 LUTs but does not raise the clock (58.96 and 39.14 MHz), so it is off by default.
