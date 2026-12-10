# Models

This directory is reserved for local model weights downloaded from
[Hugging Face (`GENTEL-Lab/PhaseFlow`)](https://huggingface.co/GENTEL-Lab/PhaseFlow)
or produced during training.

Suggested layout for standalone `.safetensors` releases:

```text
artifacts/models/
  peptide_seq2phase/         model.safetensors + config.json (sequence -> 4x4 PSSI)
  peptide_bidirectional/     model.safetensors + config.json (sequence <-> 4x4 PSSI)
  protein_llps/              model.safetensors + config.json (protein LLPS backbone)
  protein_dpr/               model.safetensors / model_ema.safetensors + config.json (DPR heads & bridge)
```

Model files are intentionally ignored by Git. Download weights from Hugging Face:

```bash
hf download GENTEL-Lab/PhaseFlow --local-dir artifacts/models
```
