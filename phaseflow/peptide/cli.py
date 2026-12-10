"""CLI entry point for predicting 4x4 phase diagrams from peptide sequences."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import List

import pandas as pd
import torch

from .tokenizer import AminoAcidTokenizer
from .utils import load_peptide_model, set_seed

PHASE_COLUMNS = [f"group_{i}{j}" for i in range(1, 5) for j in range(1, 5)]


def parse_args(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(description="Predict 4x4 PSSI phase diagrams from sequences.")
    parser.add_argument(
        "--checkpoint",
        default="GENTEL-Lab/PhaseFlow",
        help="Safetensors directory, .pt checkpoint path, or Hugging Face repo ID (default: GENTEL-Lab/PhaseFlow).",
    )
    parser.add_argument(
        "--subfolder",
        default=None,
        help="Optional Hugging Face subfolder (e.g. peptide_seq2phase or peptide_bidirectional).",
    )
    parser.add_argument("--input_file", required=True, help="Text, FASTA, or CSV file containing sequences.")
    parser.add_argument("--output", required=True, help="Output CSV path.")
    parser.add_argument("--sequence_col", default="AminoAcidSequence", help="CSV sequence column name.")
    parser.add_argument("--batch_size", type=int, default=64)
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    parser.add_argument("--method", default="euler", help="ODE method for flow matching models.")
    parser.add_argument("--max_seq_len", type=int, default=None, help="Override max sequence length.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for deterministic sampling.")
    return parser.parse_args(argv)


def read_sequences(path: str | Path, sequence_col: str = "AminoAcidSequence") -> List[str]:
    input_path = Path(path)
    suffix = input_path.suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(input_path)
        if sequence_col not in df.columns:
            raise ValueError(f"Column '{sequence_col}' not found in {input_path}")
        return df[sequence_col].dropna().astype(str).tolist()

    with open(input_path, "r", encoding="utf-8") as handle:
        lines = [line.strip() for line in handle if line.strip()]

    if suffix in {".fa", ".fasta"} or (lines and lines[0].startswith(">")):
        sequences: List[str] = []
        current: List[str] = []
        for line in lines:
            if line.startswith(">"):
                if current:
                    sequences.append("".join(current))
                    current = []
            else:
                current.append(line)
        if current:
            sequences.append("".join(current))
        return sequences

    return lines


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    if args.seed is not None:
        set_seed(args.seed)

    sequences = read_sequences(args.input_file, args.sequence_col)
    if not sequences:
        raise ValueError(f"No sequences found in {args.input_file}")

    model, model_config = load_peptide_model(
        args.checkpoint,
        device=args.device,
        subfolder=args.subfolder,
        strict=True,
    )
    tokenizer = AminoAcidTokenizer()
    max_seq_len = args.max_seq_len or model_config.get("max_seq_len", 32)

    rows = []
    for start in range(0, len(sequences), args.batch_size):
        batch = sequences[start:start + args.batch_size]
        input_ids = tokenizer.batch_encode(batch, max_len=max_seq_len, return_tensors=True).to(args.device)
        attention_mask = (input_ids != tokenizer.PAD_ID).long()
        seq_len = torch.tensor([len(tokenizer.build_input_sequence(seq)) for seq in batch], device=args.device)

        with torch.no_grad():
            if getattr(model, "diffusion_type", "flow_matching") == "ddpm":
                phase = model.generate_phase(input_ids, attention_mask, seq_len, num_steps=50, use_ddim=True)
            else:
                phase = model.generate_phase(input_ids, attention_mask, seq_len, method=args.method)

        for sequence, values in zip(batch, phase.cpu().tolist()):
            row = {"AminoAcidSequence": sequence}
            row.update({col: val for col, val in zip(PHASE_COLUMNS, values)})
            rows.append(row)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["AminoAcidSequence", *PHASE_COLUMNS])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} predictions to {output_path}")


if __name__ == "__main__":
    main()
