# RISC-V core with INT8 instructions for keyword spotting

A 32-bit RISC-V processor written in SystemVerilog, with two custom instructions that speed up quantised neural networks. It comes in two versions, single-cycle and 5-stage pipelined, and both run the MLPerf Tiny keyword-spotting model as bare-metal C.

One inference drops from 11.7 million cycles to 3.4 million (**3.48× fewer**) compared with the same core using ordinary multiply instructions. Every layer's output matches TensorFlow Lite's reference kernels byte for byte.

![The pipelined datapath](pipelined/docs/pipeline.png)

## What's in the core

- RV32I plus Zmmul (`mul`, `mulh`, `mulhsu`, `mulhu`; no divide)
- `DOT4.S8 rd, rs1, rs2`: multiplies four pairs of signed bytes and adds all four products to `rd`
- `CLIP.S8 rd, rs1`: clamps a value to the INT8 range
- Pipelined version: forwarding on all three source operands, a one-cycle load-use stall, branches decided in EX, block-RAM memories

The instructions are used from C through inline assembly, so the stock GCC toolchain works unmodified.

## Results

Cycles for one inference (mean of 12 recorded words):

| Instructions used | Single-cycle | Pipelined | Pipelined time |
|---|---:|---:|---:|
| RV32I only | 333.3 M | 457.2 M | 7.72 s |
| + Zmmul | 11.72 M | 12.50 M | 210.9 ms |
| + DOT4.S8 and CLIP.S8 | **3.37 M** | **3.56 M** | **60.0 ms** |

Vivado 2026.1, placed and routed for the PYNQ-Z2 (Zynq-7020):

| | Single-cycle | Pipelined |
|---|---:|---:|
| Maximum clock | 40.5 MHz | 59.3 MHz |
| LUTs | 11,061 | 1,784 |
| Flip-flops | 42 | 621 |
| Block RAM tiles | 0 | 24 |
| DSP slices | 4 | 4 |

The clock figures, and the times based on them, are Vivado timing estimates. The design has not been run on a board. Per-layer numbers are in [`single_cycle/kws/results.md`](single_cycle/kws/results.md) and [`pipelined/results.md`](pipelined/results.md).

## Tests

| Test | Result |
|---|---|
| Single-cycle testbenches (every module, plus whole-core programs) | 13/13 pass |
| Pipelined testbenches (including 27 directed hazard cases) | 18/18 pass |
| Random programs, register trace compared with our instruction simulator | 300/300 match |
| Keyword-spotting model with the custom instructions, in RTL on both cores, every layer against TFLite | 20/20 inputs byte-exact |
| MLPerf Tiny test set (1,000 files) on the instruction simulator | same scores as TFLite on every file, 90.1% accuracy |

We also planted 25 bugs on purpose (a missing forwarding path, a wrong sign extension, a wrong rounding mode and so on) to check that the tests can fail. All 25 were caught.

## Running it

You need [Icarus Verilog](https://github.com/steveicarus/iverilog) 12 or later and Python 3.9 or later on your PATH.

```bash
python single_cycle/sim/run_tests.py
python pipelined/sim/run_tests.py
```

Each suite finishes in under a minute. To run the whole keyword-spotting model on the RTL (10 to 20 minutes per core):

```bash
python single_cycle/sim/run_tests.py kws
python pipelined/sim/run_tests.py kws
```

The compiled programs are committed, so none of this needs a RISC-V toolchain.

## Layout

| Folder | Contents |
|---|---|
| [`single_cycle/`](single_cycle/) | the single-cycle core, the keyword-spotting software, the instruction simulator |
| [`pipelined/`](pipelined/) | the 5-stage core; it shares most of its modules with `single_cycle/` |
| [`fpga/`](fpga/) | Vivado build script and PYNQ-Z2 wrapper for both cores |

To find your way around the code, start with `riscv_core.sv` in `single_cycle/rtl/`, then the one in `pipelined/rtl/`. Each is the top level of its core, and the comment at the top explains how the stages connect.

## Limitations

- No traps, CSRs, interrupts or caches, and misaligned loads and stores are not supported.
- `DOT4.S8` is the pipelined core's slowest path and sets its clock. Splitting it over two stages would shorten it.
- Depthwise layers barely benefit from `DOT4.S8` and take 42% of the single-cycle core's cycles.
- The model starts from precomputed MFCC features; audio processing is not done on the core.

## Authors

Bilal Ahmad Khan and Mohammed Ameen Abdullah. B.Tech minor project, Department of Computer Engineering, Jamia Millia Islamia, New Delhi, 2026.

## Licence

Our code is under the [MIT licence](LICENSE). The keyword-spotting model comes from [MLCommons Tiny](https://github.com/mlcommons/tiny) and is under Apache 2.0. [THIRD_PARTY.md](THIRD_PARTY.md) lists everything that isn't ours.
