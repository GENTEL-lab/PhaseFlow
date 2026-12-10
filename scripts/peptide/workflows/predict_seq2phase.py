"""Predict 4x4 phase diagrams from amino acid sequences."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from phaseflow.peptide.cli import PHASE_COLUMNS, main, parse_args, read_sequences
from phaseflow.peptide.utils import load_peptide_model


def load_model(checkpoint_path: str, device: str, subfolder: str | None = None):
    return load_peptide_model(checkpoint_path, device=device, subfolder=subfolder, strict=True)


__all__ = ["PHASE_COLUMNS", "load_model", "main", "parse_args", "read_sequences"]


if __name__ == "__main__":
    main()
