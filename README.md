# PhaseFlow: A Unified Multi-Modal Generative Model for Phase-Separating Proteins

<div align="center">
  <img src="figures/PhaseFlow.png" alt="PhaseFlow" width="900">
</div>

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](pyproject.toml)
[![Models](https://img.shields.io/badge/Models-Hugging%20Face-blue)](https://huggingface.co/GENTEL-Lab/PhaseFlow)
[![Datasets](https://img.shields.io/badge/Datasets-Coming%20Soon-lightgrey)](#models-and-datasets)
[![Online Demo](https://img.shields.io/badge/Online%20Demo-phaseflow.bio-7C3AED)](https://phaseflow.bio/)
[![License](https://img.shields.io/badge/License-Apache--2.0-blue)](LICENSE)

</div>

<div align="center"><i>A unified multi-modal generative model that connects amino-acid sequences, phase diagrams, residue context, structure-derived features, protein graphs, LLPS propensity, DPR localization, and mutation-effect scoring.</i></div>

<br>

<p align="center">
  <a href="#quick-start"><img src="https://img.shields.io/badge/Get%20Started-Quick%20Start-0A66C2?style=for-the-badge" alt="Get Started: Quick Start"></a>
  <a href="#installation"><img src="https://img.shields.io/badge/Install-PhaseFlow-16A5A8?style=for-the-badge" alt="Install PhaseFlow"></a>
  <a href="https://phaseflow.bio/"><img src="https://img.shields.io/badge/Try%20Online-PhaseFlow-7C3AED?style=for-the-badge" alt="Try PhaseFlow online"></a>
</p>

<br>

## Model Overview

PhaseFlow is organized around one modeling goal: learn how sequence-level,
phase-diagram, and protein-context signals map into phase-separation behavior,
then use those learned mappings for prediction, localization, and design.

| Signal family | Role in PhaseFlow |
| --- | --- |
| Peptide sequence tokens | Sequence-to-phase prediction and phase-conditioned sequence generation |
| 4x4 PSSI phase diagrams | Compact representation of phase-separation score landscapes |
| Flow Matching and causal language modeling | Fast phase-diagram regression and target-conditioned peptide design |
| Protein residue context | Protein-level LLPS prediction and residue-level DPR scanning |
| ESM2, physicochemical, disorder, structure, graph, and local-context features | Multi-modal protein representations for protein tasks |
| Ordered bridge tokens | Transfer short-peptide sequence-phase knowledge into protein modeling |

## Application

<p align="center">
  <img src="figures/application.svg" alt="PhaseFlow application overview" width="980">
</p>

PhaseFlow supports a connected set of phase-separation applications: designing
peptide sequences from target phase diagrams, predicting phase diagrams from
candidate sequences, scanning proteins for LLPS-driving regions,
and estimating mutation effects on phase-separation behavior. These workflows
share the same sequence-phase modeling foundation while exposing outputs that
map naturally to peptide design, protein annotation, and mutagenesis analysis.

## Unified Model Architecture

### Short-Peptide Sequence-Phase Generator

<p align="center">
  <img src="figures/peptide/architecture-peptide-complete.svg" alt="Short-peptide PhaseFlow architecture" width="900">
</p>

The short-peptide module is the bidirectional sequence-phase model. For
sequence-to-phase prediction, peptide tokens and phase-grid tokens pass through
shared Transformer blocks and a Flow Matching velocity head to predict a 4x4
PSSI diagram. For phase-to-sequence design, the same architecture conditions on
the target phase diagram and uses causal language modeling to generate peptide
sequences.

### Protein LLPS And DPR Model

<p align="center">
  <img src="figures/protein/architecture.svg" alt="Protein PhaseFlow architecture" width="960">
</p>

The protein module handles protein-scale context separately from the
short-peptide task. It combines residue-level ESM2, physicochemical, disorder,
structure-derived, graph, and local-context features, then bridges peptide
sequence-phase knowledge through ordered bridge tokens and residue-query
cross-attention. The outputs are protein-level LLPS probability and DPR scanner
profiles that are post-processed into droplet-promoting region calls.

<br>

## Key Results

The values below are summarized from the tracked configs, audit reports, and
figure artifacts in this repository. Detailed provenance remains in
[`configs/protein/`](configs/protein/README.md) and [`docs/protein/`](docs/protein/README.md).

| Task | Evaluation setting | PhaseFlow result |
| --- | --- | --- |
| Protein LLPS | PPMC full panel | AUPRC 0.752, AUROC 0.874 |
| Protein LLPS | threshold 0.5 | MCC 0.549, F1 0.676 |
| Peptide phase prediction | complete held-out peptide diagrams | Spearman 0.4168, Pearson 0.4219, MSE 0.5652 |
| Flow Matching vs DDPM | matched peptide phase-grid comparison | mean Spearman 0.559 vs 0.277; MSE 0.570 vs 1.315 |
| DPR localization | PhasePro, p257 readout | residue AUPRC 0.712, top-5 enrichment 1.813 |
| DPR region calling | IoU 0.25 region matching | recall 0.580, precision 0.638, segment F1 0.608 |
| Mutation effects | TDP-43 point-mutation panels | strongest average ranking/classification metrics among compared methods in the included benchmark summary |

<br>

## Key Modules

| Module | Path | Description |
| --- | --- | --- |
| Peptide core package | `phaseflow/peptide/` | Tokenizer, peptide Transformer, Flow Matching/DDPM model, safe weight loader, CLI |
| Protein package | `phaseflow/protein/` | Protein model structure, data contracts, reusable feature/structure functions, objectives, metrics, and post-processing |
| Peptide configs | `configs/peptide/` | Lightweight peptide training defaults |
| Protein configs | `configs/protein/` | LLPS and DPR training configurations |
| Peptide scripts | `scripts/peptide/` | Training, inference, evaluation, and analysis scripts |
| Protein scripts | `scripts/protein/` | Reproduction workflows for data construction, training, evaluation, release validation, and benchmark utilities |
| Examples | `examples/` | Self-contained peptide demo inputs and phase-to-sequence example |
| Tests | `tests/` | Peptide smoke tests and focused protein tests |
| Figures | `figures/` | Curated README and paper-result figures |
| Local artifacts | `artifacts/` | Placeholder for local datasets, model downloads, and curated result artifacts |

<br>

<details>
<summary><kbd>Table of Contents</kbd></summary>

<br>

- [Model Overview](#model-overview)
- [Application](#application)
- [Unified Model Architecture](#unified-model-architecture)
- [Key Results](#key-results)
- [Key Modules](#key-modules)
- [Public Resources](#public-resources)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Models And Datasets](#models-and-datasets)
- [Short-Peptide Usage](#short-peptide-usage)
- [Protein Usage](#protein-usage)
- [Evaluation And Checks](#evaluation-and-checks)
- [Input And Output Formats](#input-and-output-formats)
- [Artifact Policy](#artifact-policy)
- [Figures](#figures)
- [Citation](#citation)
- [License](#license)

<br>

</details>

<br>

## Public Resources

| Resource | Link | Purpose |
| --- | --- | --- |
| Source code | [GitHub: GENTEL-lab/PhaseFlow](https://github.com/GENTEL-lab/PhaseFlow) | Installation, workflows, configurations, and documentation |
| Pretrained weights | [Hugging Face: GENTEL-Lab/PhaseFlow](https://huggingface.co/GENTEL-Lab/PhaseFlow) | Standalone `.safetensors` weights for peptide, protein LLPS, and DPR models |
| Training data | `GENTEL-Lab/OpenPhase` | **Coming soon** — public peptide, LLPS, and DPR research-data packages (planned upon manuscript release) |
| Online demo | [phaseflow.bio](https://phaseflow.bio/) | Interactive web tools for prediction, design, DPR scanning, and mutagenesis |

## Quick Start

### 1. Install and verify locally (no downloads required)

```bash
git clone https://github.com/GENTEL-lab/PhaseFlow.git
cd PhaseFlow
conda env create -f environment.yml
conda activate phaseflow
python -m pip install -e .

OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES="" python -m unittest discover \
  -s tests/peptide -p test_phaseflow_smoke.py -v
```

### 2. Python API (auto-downloads `.safetensors` from Hugging Face)

```python
import torch
from phaseflow import AminoAcidTokenizer, PhaseFlow

model = PhaseFlow.from_pretrained("GENTEL-Lab/PhaseFlow", subfolder="peptide_seq2phase")
tokenizer = AminoAcidTokenizer()
ids = tokenizer.batch_encode(["ACDEFGHIKLMNPQRSTVWY"], max_len=32, return_tensors=True)
mask = (ids != tokenizer.PAD_ID).long()
seq_len = torch.tensor([len(tokenizer.build_input_sequence("ACDEFGHIKLMNPQRSTVWY"))])
pred_pssi_4x4 = model.generate_phase(ids, mask, seq_len, method="euler")
```

### 3. CLI Quick Start

Download the standalone `.safetensors` weights into `artifacts/models/`:

```bash
python -m pip install huggingface_hub safetensors
hf download GENTEL-Lab/PhaseFlow --local-dir artifacts/models
```

Predict 4x4 PSSI phase diagrams from [`examples/sequences.txt`](examples/sequences.txt):

```bash
bash scripts/peptide/infer.sh \
  artifacts/models/peptide_seq2phase \
  examples/sequences.txt \
  artifacts/results/peptide/predicted_phases.csv \
  auto
```

Or run the self-contained phase-to-sequence generation demo using [`examples/target_phases.csv`](examples/target_phases.csv):

```bash
python examples/phase2seq_demo.py \
  --checkpoint artifacts/models/peptide_bidirectional \
  --input_csv examples/target_phases.csv \
  --num_samples 4
```

See [docs/VERIFICATION.md](docs/VERIFICATION.md) for the verified server environment, expected reference outputs ([`examples/observed_seq2phase_cpu.csv`](examples/observed_seq2phase_cpu.csv)), and CPU timing details.

## Installation

### Local source install

```bash
conda env create -f environment.yml
conda activate phaseflow
python -m pip install -e .
```

Install optional protein and test dependencies:

```bash
python -m pip install -e ".[protein,test]"
```

Install optional feature-generation dependencies:

```bash
python -m pip install -e ".[plm,starling]"
```

The default source install is intended for code reuse, peptide workflows, and
lightweight checks. Protein reproduction requires external data, feature
stores, and model checkpoints that are not committed to Git.

## Models And Datasets

Pretrained weights are distributed as clean, standalone `.safetensors` components
(with optimizer and training state stripped) on
[Hugging Face (`GENTEL-Lab/PhaseFlow`)](https://huggingface.co/GENTEL-Lab/PhaseFlow).

Suggested local layout:

```text
artifacts/
  data/
    peptide/                 Phase-diagram CSV/NPZ data and split files
    protein/                 Manifests, feature stores, benchmark inputs
  models/
    peptide_seq2phase/       model.safetensors + config.json (seq -> 4x4 PSSI)
    peptide_bidirectional/   model.safetensors + config.json (seq <-> 4x4 PSSI)
    protein_llps/            model.safetensors + config.json (protein LLPS backbone)
    protein_dpr/             model.safetensors / model_ema.safetensors + config.json (DPR heads & bridge)
```

| Resource | Local target | Status |
| --- | --- | --- |
| Peptide `seq2phase` weights | `artifacts/models/peptide_seq2phase/` | [Available on Hugging Face](https://huggingface.co/GENTEL-Lab/PhaseFlow) |
| Peptide bidirectional weights | `artifacts/models/peptide_bidirectional/` | [Available on Hugging Face](https://huggingface.co/GENTEL-Lab/PhaseFlow) |
| Protein LLPS weights | `artifacts/models/protein_llps/` | [Available on Hugging Face](https://huggingface.co/GENTEL-Lab/PhaseFlow) |
| Protein DPR weights (`raw` & `ema`) | `artifacts/models/protein_dpr/` | [Available on Hugging Face](https://huggingface.co/GENTEL-Lab/PhaseFlow) |
| OpenPhase training data (`GENTEL-Lab/OpenPhase`) | `artifacts/data/peptide/` | Coming soon (planned upon manuscript release) |
| Protein feature/data bundle | `artifacts/data/protein/` | Coming soon (planned upon manuscript release) |

> [!NOTE]
> `load_peptide_model` and `PhaseFlow.from_pretrained` support both the new
> standalone `.safetensors` directories and legacy `.pt` / unified `dpr_v6_checkpoint`
> files, loading with `strict=True` by default to prevent silent weight mismatches.

## Short-Peptide Usage

### Train

```bash
bash scripts/peptide/train.sh \
  --config configs/peptide/peptide.yaml \
  --data artifacts/data/peptide/phase_diagram_original_scale.csv \
  --output-dir outputs/peptide \
  --gpu 0 \
  --foreground
```

### Predict phase diagrams from sequences

```bash
phaseflow-predict \
  --checkpoint artifacts/models/peptide_seq2phase \
  --input_file examples/sequences.txt \
  --output artifacts/results/peptide/predicted_phases.csv
```

### Generate sequences from target phase diagrams

```bash
python examples/phase2seq_demo.py \
  --checkpoint artifacts/models/peptide_bidirectional \
  --input_csv examples/target_phases.csv \
  --num_samples 4
```

### Evaluate peptide models

```bash
python scripts/peptide/workflows/evaluate_seq2phase.py \
  --test_path artifacts/data/peptide/test_set.csv \
  --models_dir outputs/peptide
```

## Protein Usage

The protein code is packaged under `phaseflow.protein`. Full reproduction
workflows live in [docs/protein/reproduction.md](docs/protein/reproduction.md).

Protein training configurations:

- [`configs/protein/llps.yaml`](configs/protein/llps.yaml)
- [`configs/protein/dpr.yaml`](configs/protein/dpr.yaml)

### IDR sliding-window PhaseFlow scoring

```bash
python scripts/protein/inference/predict_protein_dpr.py \
  --input examples/sequences.txt \
  --checkpoint artifacts/models/peptide_seq2phase \
  --output runs/protein/idr_phaseflow_profiles.jsonl \
  --csv runs/protein/idr_phaseflow_profiles.csv
```

### DPR training entry point

```bash
torchrun --nproc_per_node=8 scripts/protein/run.py train-dpr \
  --config configs/protein/dpr.yaml \
  --arm dpr \
  --updates 50 \
  --output-root runs/dpr
```

### Protein figures

```bash
python artifacts/results/protein/scripts/figures/plot_llps_benchmark.py --help
python artifacts/results/protein/scripts/figures/plot_dpr_benchmark.py --help
python artifacts/results/protein/scripts/figures/plot_model_architecture.py \
  --output-dir runs/figures/protein
```

## Evaluation And Checks

Short-peptide checks:

```bash
python -m compileall phaseflow scripts/peptide examples tests/peptide
python -m unittest discover -s tests/peptide -v
```

Protein checks (requires `pip install -e ".[protein,test]"`):

```bash
python -m compileall phaseflow/protein scripts/protein tests/protein
python -m pytest tests/protein/ -v
```

## Input And Output Formats

### Peptide sequence input

`scripts/peptide/infer.sh` and `phaseflow-predict` accept a `.txt` file with one
amino-acid sequence per line, a `.fasta`/`.fa` file, or a `.csv` with an
`AminoAcidSequence` column.

```text
ACDEFGHIKLMNPQRSTVWY
GGGGGSSSSSQQQQQNNNNN
```

### Peptide phase output

Sequence-to-phase inference writes a CSV with the sequence and 16 PSSI columns:

```text
AminoAcidSequence,group_11,group_12,...,group_44
ACDEFGHIKLMNPQRSTVWY,0.2707,0.2130,...,-0.2575
```

### Protein IDR helper output

The IDR helper writes JSONL profiles and an optional compact CSV:

```json
{"id":"IDR_000","length":120,"window_sizes":[20],"pssi_mean":0.14}
```

## Artifact Policy

Git tracks code, configs, docs, tests, and curated lightweight figures/results.
It does not track raw datasets, generated feature stores, model checkpoints,
training logs, or large runtime outputs.

## Figures

### Protein LLPS

<table>
  <tr>
    <td align="center" width="50%">
      <img src="figures/protein/llps_benchmark.png" alt="Protein LLPS benchmark" width="100%">
      <br><i>Protein-level LLPS benchmark.</i>
    </td>
    <td align="center" width="50%">
      <img src="figures/protein/llps_ablation.png" alt="Protein LLPS ablation" width="100%">
      <br><i>Input-stream and weak-supervision ablations.</i>
    </td>
  </tr>
</table>

### DPR Localization

<table>
  <tr>
    <td align="center" width="50%">
      <img src="figures/protein/dpr_benchmark.png" alt="DPR benchmark" width="100%">
      <br><i>Residue- and region-level DPR benchmark.</i>
    </td>
    <td align="center" width="50%">
      <img src="figures/protein/dpr_ablation.png" alt="DPR ablation" width="100%">
      <br><i>DPR scanner input and bridge ablations.</i>
    </td>
  </tr>
</table>

<p align="center">
  <img src="figures/protein/phasepro_dpr_12exp.png" alt="PhaSePro DPR examples" width="860">
  <br><i>Representative DPR profiles on PhasePro proteins.</i>
</p>

### Peptide Phase Prediction And Design

<table>
  <tr>
    <td align="center" width="50%">
      <img src="figures/peptide/model_comparison.svg" alt="Peptide model comparison" width="100%">
      <br><i>Flow Matching and DDPM phase-diagram comparison.</i>
    </td>
    <td align="center" width="50%">
      <img src="figures/peptide/inference-time-optimization.svg" alt="Inference-time optimization" width="100%">
      <br><i>Phase-conditioned generation and rescoring loop.</i>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="figures/peptide/denovo_analysis_top5.svg" alt="Top tendency de novo peptide analysis" width="100%">
      <br><i>Generated high-tendency peptide candidates.</i>
    </td>
    <td align="center" width="50%">
      <img src="figures/peptide/denovo_analysis_bottom5.svg" alt="Low tendency de novo peptide analysis" width="100%">
      <br><i>Generated low-tendency peptide candidates.</i>
    </td>
  </tr>
</table>

### Mutation Effects

<table>
  <tr>
    <td align="center" width="50%">
      <img src="figures/peptide/mutation_metrics.png" alt="Mutation benchmark metrics" width="100%">
      <br><i>TDP-43 point-mutation benchmark summary.</i>
    </td>
    <td align="center" width="50%">
      <img src="figures/peptide/multi_mutation_dose.png" alt="Multi-mutation dose response" width="100%">
      <br><i>Within-panel W-to-G multi-mutant trend.</i>
    </td>
  </tr>
</table>

## Citation

Citation details (BibTeX and manuscript DOI) will be added upon public release of the paper.

## License

This project is licensed under the Apache License, Version 2.0. See
[`LICENSE`](LICENSE) for details.
