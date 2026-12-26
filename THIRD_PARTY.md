# Third-party material

**MLPerf Tiny keyword-spotting model** (Apache 2.0, from [mlcommons/tiny](https://github.com/mlcommons/tiny))
- `single_cycle/kws/model/kws_ref_model.tflite`, unmodified
- `single_cycle/kws/gen/kws_tables.c`, `kws_tables.h` and the `kws_*.hex` images contain its weights, converted by `kws/ref/gen_kws.py`
- The licence text is in [`single_cycle/kws/model/LICENSE`](single_cycle/kws/model/LICENSE)

**libgcc** (GPLv3 with the GCC Runtime Library Exception)
- The RV32I-only program images (`kws_rv32i`, `hello_rv32i`) contain its multiply and divide routines

**PYNQ-Z2 pin constraints**
- The pin assignments in `fpga/pynq_z2.xdc` come from TUL's PYNQ-Z2 master constraints file

**Not included: EEMBC test recordings**
- The 12 recorded words in the results, and the 1,000-file test set, are feature files from [eembc/energyrunner](https://github.com/eembc/energyrunner). They are copyright EEMBC and have no open licence, so `single_cycle/kws/ref/fetch_eembc.py` downloads them instead.

**Reference design**
- We compared our work with [HafizMutahirAhmed/RV32I-5-Stage-Processor](https://github.com/HafizMutahirAhmed/RV32I-5-Stage-Processor) while building our own core. None of its code is in this repository.
