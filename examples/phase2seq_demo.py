#!/usr/bin/env python3
"""Small phase-to-sequence generation demo."""

import argparse
import sys
from pathlib import Path

import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from phaseflow import AminoAcidTokenizer, load_peptide_model
from phaseflow.peptide.utils import set_seed


PHASE_COLUMNS = [f"group_{i}{j}" for i in range(1, 5) for j in range(1, 5)]


def parse_args():
    parser = argparse.ArgumentParser(description="Generate sequences from target phase diagrams.")
    parser.add_argument(
        "--checkpoint",
        default="artifacts/models/peptide_bidirectional",
        help="Path to a bidirectional PhaseFlow checkpoint/safetensors directory or HF repo ID.",
    )
    parser.add_argument("--subfolder", default=None, help="Optional HF subfolder (e.g. peptide_bidirectional).")
    parser.add_argument(
        "--input_csv",
        default="examples/target_phases.csv",
        help="CSV containing target 4x4 phase diagram columns (group_11..group_44).",
    )
    parser.add_argument("--num_samples", type=int, default=4)
    parser.add_argument("--max_len", type=int, default=20)
    parser.add_argument("--temperature", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    return parser.parse_args()


def load_model(checkpoint_path: str, device: str, subfolder: str | None = None):
    model, _ = load_peptide_model(checkpoint_path, device=device, subfolder=subfolder, strict=True)
    return model


def main():
    args = parse_args()
    if args.seed is not None:
        set_seed(args.seed)

    root = Path(__file__).resolve().parents[1]
    checkpoint = Path(args.checkpoint)
    input_csv = Path(args.input_csv)
    if checkpoint.exists() or (root / checkpoint).exists():
        if not checkpoint.is_absolute():
            checkpoint = root / checkpoint
        checkpoint_arg: str = str(checkpoint)
    else:
        checkpoint_arg = args.checkpoint

    if not input_csv.is_absolute():
        input_csv = root / input_csv

    model = load_model(checkpoint_arg, args.device, subfolder=args.subfolder)
    tokenizer = AminoAcidTokenizer()

    df = pd.read_csv(input_csv).head(args.num_samples)
    phase_values = df[PHASE_COLUMNS].fillna(0.0).values
    phase_tensor = torch.tensor(phase_values, dtype=torch.float32, device=args.device)

    with torch.no_grad():
        _, generated = model.generate_sequence(
            phase_tensor,
            tokenizer,
            max_len=args.max_len,
            temperature=args.temperature,
        )

    for idx, sequence in enumerate(generated, start=1):
        print(f"{idx}\t{sequence}")


if __name__ == "__main__":
    main()
