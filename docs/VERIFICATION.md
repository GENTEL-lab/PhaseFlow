# Environment Verification & Reference Timings

Dependency requirements are declared in [pyproject.toml](../pyproject.toml) and
[environment.yml](../environment.yml). Minimum version constraints describe the
installation requirements; they are not a record of every environment tested.

## Verified Server Environment

The following existing Linux environment was inspected on 16 September 2026 and used
to build/install the package and run the CPU smoke tests:

| Component | Verified version or configuration |
| --- | --- |
| Operating system | Ubuntu 22.04.4 LTS, x86_64; Linux 5.15.0-105-generic |
| CPU | Intel Xeon Platinum 8352V, 2.10 GHz |
| Python | 3.10.19 |
| PyTorch | 2.10.0; CUDA build 12.8 |
| NumPy / pandas / SciPy | 2.2.6 / 2.3.3 / 1.15.3 |
| PyYAML / tqdm | 6.0.3 / 4.67.3 |
| einops / rotary-embedding-torch | 0.8.2 / 0.8.9 |
| torchdiffeq / POT | 0.2.5 / 0.9.6.post1 |
| Matplotlib | 3.10.8 |
| setuptools / wheel / pip | 80.10.2 / 0.46.3 / 26.0.1 |

This is a package-installation and CPU smoke-test environment, not a claim that
all manuscript experiments or optional protein workflows were validated in it.
The server has NVIDIA A100-SXM4-80GB GPUs and driver 580.95.05, though GPUs were
disabled for CPU checks. Windows and macOS have not been validated as full training
environments.

## Installation Smoke Test

Running the peptide smoke test on CPU with `OMP_NUM_THREADS=1`:

```bash
OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES="" python -m unittest discover \
  -s tests/peptide -p test_phaseflow_smoke.py -v
```

Expected output: all tests pass with `OK` and zero skips.

## Pretrained Peptide Prediction Reference

Running sequence-to-phase prediction on [`examples/sequences.txt`](../examples/sequences.txt)
using `peptide_seq2phase` (originally `output_set_flow32_lm0_missing15`, `lm_loss_weight=0`)
produced 2 rows with 16 normalized PSSI columns (`group_11` through `group_44`) in
**3.94 seconds wall-clock time** on CPU (`OMP_NUM_THREADS=1`):

```bash
OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES="" python scripts/peptide/workflows/predict_seq2phase.py \
  --checkpoint artifacts/models/peptide_seq2phase \
  --input_file examples/sequences.txt \
  --output artifacts/results/peptide/predicted_phases.csv \
  --device cpu --method euler --batch_size 32 --seed 42
```

A recorded reference output is included in [`examples/observed_seq2phase_cpu.csv`](../examples/observed_seq2phase_cpu.csv).
Because the weights use normalized phase targets, outputs are on the normalized PSSI scale.
Use `peptide_bidirectional` (`lm_loss_weight=1`) for phase-conditioned sequence generation
(`examples/phase2seq_demo.py`).
