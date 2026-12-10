# Data

This directory is reserved for datasets and generated feature stores downloaded
externally or produced locally.

Public release of the `GENTEL-Lab/OpenPhase` dataset package is **coming soon**
(planned upon manuscript release). For offline quick-start demos, see the
self-contained sample inputs under `examples/`.

Suggested layout:

```text
artifacts/data/
  peptide/                 Short-peptide phase-diagram CSV/NPZ data
  protein/                 Protein manifests, feature stores, and benchmarks
```

Model checkpoints should not be stored here. Use `artifacts/models/` for local
model downloads.
