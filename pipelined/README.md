# Pipelined core

The same instruction set as the [single-cycle core](../single_cycle/), in five stages: IF, ID, EX, MEM, WB. Decode, execute and write-back are shared with that core and live in `../single_cycle/rtl/`. `rtl/` here has the rest: the pipeline registers, the hazard and forwarding units, and the fetch and memory stages, whose memories read synchronously so that they fit in block RAM.

![The pipelined datapath](docs/pipeline.png)

## How hazards are handled

| Situation | What happens | Cost |
|---|---|---:|
| An operand comes from one of the two instructions ahead | forwarded from EX/MEM or MEM/WB, for rs1, rs2 and rs3 | 0 |
| An operand is being written back in the same cycle | register-file bypass | 0 |
| An operand comes from the load just ahead | stall | 1 cycle |
| Taken branch, `jal`, `jalr` | decided in EX, the two instructions behind are flushed | 2 cycles |

rs3 is `DOT4.S8`'s accumulator. It has its own forwarding path, so a chain of `DOT4.S8` into one register never stalls.

Instruction memory is addressed with the next PC, and a data-memory access starts at the end of EX. That way synchronous memories don't add a fetch cycle.

## Tests

Run these from this folder:

```bash
python sim/run_tests.py                # all 18 testbenches
python sim/run_tests.py kws            # the whole KWS model, about 20 minutes
python sim/run_tests.py random_slow    # 300 new random programs (needs gcc)
```

The hazard and random programs compare every register write with the instruction simulator. The hazard cases also check the exact number of stall and flush cycles. `programs/gen_hazards.py` and `programs/gen_random.py` generate them.

## Results

| KWS build | Cycles | CPI | Load-use stall cycles | Flush cycles |
|---|---:|---:|---:|---:|
| `rv32i` | 457.2 M | 1.372 | 7.4 k | 123.9 M |
| `zmmul` | 12.50 M | 1.066 | 370.5 k | 405.0 k |
| `int8` | 3.56 M | 1.056 | 21 | 187.3 k |

`rv32i` uses base instructions only, `zmmul` adds the multiplies, and `int8` adds `DOT4.S8` and `CLIP.S8`. The `int8` build hardly stalls because `kws.c` loads each word one `DOT4.S8` before the one that uses it; loading it right before would cost about 13% of the cycles. [`results.md`](results.md) has the per-layer numbers.

At their estimated maximum clocks (59.3 and 40.5 MHz), this core runs the `int8` build 1.39× faster than the single-cycle core and uses about a sixth of the LUTs.

## What limits the clock

The slowest path takes 16.8 ns: through the forwarding mux, `DOT4.S8`'s four multipliers and adder tree, and into EX/MEM. Building the multipliers from DSP slices does not help, because without pipeline registers inside them they are no faster than LUTs. Splitting `DOT4.S8` across EX and MEM would.

There is no branch prediction. The stall check also compares the rs1 and rs2 fields even when an instruction doesn't use them, which costs the `zmmul` build about 1% in unnecessary stalls.
