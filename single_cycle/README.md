# Single-cycle core

RV32I + Zmmul + two custom INT8 instructions, one instruction per clock. This folder also holds what both cores share: the keyword-spotting (KWS) software, its Python reference, and the instruction simulator.

![Single-cycle datapath](docs/datapath.png)

| Path | Contents |
|---|---|
| `rtl/` | the core; `riscv_core.sv` is the top level |
| `tb/`, `sim/run_tests.py` | one testbench per module, three for the whole core, and the script that runs them |
| `programs/` | the `smoke` and `dot64` test programs |
| `sim/iss/rv32iss.c` | instruction simulator, the golden model for both cores |
| `kws/sw/` | the model in bare-metal C (`kws.c`), start-up code, linker script |
| `kws/ref/` | Python reference model and the scripts that generate tables and expected outputs |
| `kws/gen/` | generated files: weight tables, compiled programs, inputs, expected outputs |
| `docs/diagrams/` | TikZ diagrams of every stage; `diagrams.pdf` has them all |

## Custom instructions

Both use the custom-0 opcode (`0001011`) in R format, with funct7 = 0.

| Instruction | funct3 | Operation |
|---|---|---|
| `DOT4.S8 rd, rs1, rs2` | `001` | `rd = rd + a0*b0 + a1*b1 + a2*b2 + a3*b3`, where `a` and `b` are the signed bytes of rs1 and rs2; wraps modulo 2³² |
| `CLIP.S8 rd, rs1` | `010` | `rd = max(-128, min(127, rs1))`; the rs2 field must be 0 |

For example, `dot4.s8 x10, x11, x12` is `0x00C5950B` and `clip.s8 x13, x10` is `0x0005268B`. `DOT4.S8` reads its accumulator through a third register-file port. Any other custom-0 encoding is illegal, and so are `div` and `rem`.

A 64-element INT8 dot product takes 48 cycles with `DOT4.S8` and 256 with byte loads and `mul`.

## Tests

Run these from this folder:

```bash
python sim/run_tests.py            # all 13 testbenches
python sim/run_tests.py -v core    # one testbench, with its full output
python sim/run_tests.py kws        # the whole KWS model, about 10 minutes
```

`tb_control` checks 194,560 encodings against a separate table of legal instructions. The other unit tests mix hand-worked edge cases with random ones.

## The keyword-spotting model

The model is the MLPerf Tiny DS-CNN: 49 × 10 INT8 features in, 12 classes out, 2.66 M multiply-accumulates. `kws.c` is built three times: `rv32i` uses base instructions only, `zmmul` adds the multiplies, and `int8` adds the custom instructions as well. The compiled images are in `kws/gen/`, for example `kws_int8.imem.hex` (code) and `kws_int8.dmem.hex` (data).

| Layer type | Share of MACs | `zmmul` cycles | `int8` cycles | Speed-up |
|---|---:|---:|---:|---:|
| Pointwise (4) | 77.1% | 8.72 M | 1.55 M | 5.62× |
| First conv | 12.0% | 1.34 M | 0.33 M | 4.06× |
| Depthwise (4) | 10.8% | 1.59 M | 1.41 M | 1.12× |
| Whole program | 100% | 11.72 M | 3.37 M | 3.48× |

Depthwise gains little because each word holds four different channels, which is not what `DOT4.S8` adds up.

To check every layer of every input on the simulator (this needs a host `gcc`):

```bash
python kws/run_all.py iss
```

A fresh clone has 8 synthetic inputs. The 12 recorded words belong to EEMBC and have to be downloaded:

```bash
pip install -r kws/ref/requirements.txt
python kws/ref/fetch_eembc.py
python kws/ref/gen_kws.py
```

`python kws/build.py` recompiles the C code. It needs the [xPack RISC-V GCC](https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack) on PATH, or `RISCV_TOOLS` set to its `bin` folder.

"Matches TFLite" means its reference kernels. TFLite's optimised kernels round differently and give slightly different bytes. Softmax is left out: the program takes the arg-max of the 12 scores, which picks the same word.

## The instruction simulator

`rv32iss` runs about 200 million instructions per second, against about 12 thousand cycles per second for the RTL in Icarus. That makes the RV32I-only build and the 1,000-file accuracy run practical. With `--pipeline` it also counts the pipelined core's cycles. The options are listed at the top of [`rv32iss.c`](sim/iss/rv32iss.c).

```bash
gcc -O2 -std=gnu11 -o build/rv32iss.exe sim/iss/rv32iss.c
```

## Known gaps

- Some undefined encodings are not flagged as illegal: loads and stores with an undefined funct3 act as `lw` and `sw`, branches with funct3 `010` or `011` are never taken, `jalr` and `fence` ignore funct3, and every SYSTEM instruction stops the run like `ebreak`.
- Misaligned loads and stores silently use the containing word.
- Memories are read combinationally, so on an FPGA they become LUTs. The pipelined core's memories are synchronous and use block RAM.
- The RV32I-only build is too slow to simulate in full in RTL (about 8 hours), so its cycle counts come from the instruction simulator, checked against the RTL on the first layer.
