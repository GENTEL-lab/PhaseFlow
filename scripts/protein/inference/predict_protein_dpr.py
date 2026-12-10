"""
PhaseFlow sliding-window phase-diagram prediction for IDR/protein sequences.

Usage:
    python scripts/protein/inference/predict_protein_dpr.py --input examples/sequences.txt --output runs/idp_phaseflow_profiles.jsonl
    python scripts/protein/inference/predict_protein_dpr.py --input proteins.fasta --checkpoint artifacts/models/peptide_seq2phase --output runs/profiles.jsonl
"""

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.protein.workflows.evaluation import (
    DEFAULT_PHASEFLOW_CHECKPOINT,
    DEFAULT_PHASEFLOW_ROOT,
    PhaseFlowFusionConfig,
    PhaseFlowWindowScorer,
)

STANDARD_AA = set("ACDEFGHIKLMNPQRSTVWY")


def read_sequences(input_path: Path) -> list[dict]:
    """Read amino-acid sequences from FASTA, TXT, CSV, or XLSX files."""
    suffix = input_path.suffix.lower()

    if suffix in {".fa", ".fasta"}:
        records = []
        seq_id = None
        chunks: list[str] = []
        with open(input_path, "r", encoding="utf-8") as handle:
            for raw in handle:
                line = raw.strip()
                if not line:
                    continue
                if line.startswith(">"):
                    if seq_id is not None and chunks:
                        seq = "".join(chunks).upper()
                        records.append({"id": seq_id, "sequence": seq, "length": len(seq)})
                    seq_id = line[1:].strip().split()[0] or f"IDR_{len(records):03d}"
                    chunks = []
                else:
                    chunks.append(line)
        if seq_id is not None and chunks:
            seq = "".join(chunks).upper()
            records.append({"id": seq_id, "sequence": seq, "length": len(seq)})
        return records

    if suffix == ".txt":
        records = []
        with open(input_path, "r", encoding="utf-8") as handle:
            for idx, raw in enumerate(handle):
                seq = raw.strip().upper()
                if seq:
                    records.append({"id": f"IDR_{idx:03d}", "sequence": seq, "length": len(seq)})
        return records

    if suffix == ".csv":
        df = pd.read_csv(input_path)
    elif suffix in {".xlsx", ".xls"}:
        try:
            df = pd.read_excel(input_path)
        except ImportError as exc:
            raise ImportError(
                "Reading Excel files requires 'openpyxl'. Install with `pip install openpyxl` "
                "or convert your input to .fasta, .txt, or .csv."
            ) from exc
    else:
        raise ValueError(f"Unsupported input format '{suffix}'. Use .fasta, .txt, .csv, or .xlsx.")

    sequences = []
    for idx, row in df.iterrows():
        for col in df.columns:
            val = str(row[col]).strip()
            if len(val) >= 20 and set(val.upper()).issubset(STANDARD_AA):
                seq_id = str(row["id"]) if "id" in df.columns and pd.notna(row["id"]) else f"IDR_{idx:03d}"
                sequences.append({"id": seq_id, "sequence": val.upper(), "length": len(val)})
                break
    return sequences


def main():
    parser = argparse.ArgumentParser(description="PhaseFlow sliding-window scoring for IDR/protein sequences")
    parser.add_argument(
        "--input",
        type=str,
        default="examples/sequences.txt",
        help="Input sequence file (.fasta, .txt, .csv, or .xlsx)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="runs/idp_phaseflow_profiles.jsonl",
        help="Output JSONL path",
    )
    parser.add_argument(
        "--csv",
        type=str,
        default=None,
        help="Optional compact CSV output path (id, sequence, pssi_16d, pssi_mean)",
    )
    parser.add_argument(
        "--phaseflow-root",
        type=str,
        default=None,
        help=f"PhaseFlow repository root (default: {DEFAULT_PHASEFLOW_ROOT})",
    )
    parser.add_argument(
        "--checkpoint",
        type=str,
        default=None,
        help=f"PhaseFlow safetensors directory, checkpoint path, or HF repo ID (default: {DEFAULT_PHASEFLOW_CHECKPOINT})",
    )
    parser.add_argument(
        "--window-sizes",
        type=str,
        default="20",
        help="Comma-separated sliding window sizes (default: 20)",
    )
    parser.add_argument("--device", type=str, default="auto", help="Compute device: auto, cpu, or cuda")
    parser.add_argument("--batch-size", type=int, default=64, help="Batch size (default: 64)")
    args = parser.parse_args()

    window_sizes = tuple(int(x.strip()) for x in args.window_sizes.split(",") if x.strip())

    input_path = Path(args.input)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    phaseflow_root = Path(args.phaseflow_root) if args.phaseflow_root else DEFAULT_PHASEFLOW_ROOT
    checkpoint = Path(args.checkpoint) if args.checkpoint else DEFAULT_PHASEFLOW_CHECKPOINT

    if not phaseflow_root.exists():
        raise FileNotFoundError(f"PhaseFlow root not found: {phaseflow_root}")

    config = PhaseFlowFusionConfig(
        phaseflow_root=phaseflow_root,
        checkpoint=checkpoint,
        device=args.device,
        batch_size=args.batch_size,
        window_sizes=window_sizes,
    )

    print("Loading PhaseFlow model...")
    scorer = PhaseFlowWindowScorer(config)
    print(f"  Device: {scorer.device}")
    print(f"  Window sizes: {window_sizes}")
    print(f"  Batch size: {args.batch_size}")

    print(f"\nReading sequences from {input_path}...")
    sequences = read_sequences(input_path)
    print(f"  Loaded {len(sequences)} sequence(s)")

    print("\nRunning sliding-window scoring...")
    results = []
    for i, item in enumerate(sequences):
        seq_id = item["id"]
        sequence = item["sequence"]
        length = item["length"]

        profile, used_windows = scorer.score_sequence(sequence)
        pssi_16d = scorer.score_sequence_global_pssi(sequence, window_size=20)

        mean_score = float(np.mean(profile)) if len(profile) else 0.0
        max_score = float(np.max(profile)) if len(profile) else 0.0
        min_score = float(np.min(profile)) if len(profile) else 0.0

        threshold = float(np.percentile(profile, 90)) if len(profile) else 0.0
        high_score_indices = np.where(profile >= threshold)[0] if len(profile) else np.array([], dtype=int)

        regions = []
        if len(high_score_indices) > 0:
            start = high_score_indices[0]
            prev = high_score_indices[0]
            for idx in high_score_indices[1:]:
                if idx - prev > 5:
                    regions.append({"start": int(start), "end": int(prev)})
                    start = idx
                prev = idx
            regions.append({"start": int(start), "end": int(prev)})

        result = {
            "id": seq_id,
            "length": length,
            "window_sizes": list(used_windows),
            "profile": [float(x) for x in profile],
            "pssi_16d": [float(x) for x in pssi_16d],
            "pssi_mean": float(np.mean(pssi_16d)) if len(pssi_16d) else 0.0,
            "stats": {
                "mean": mean_score,
                "max": max_score,
                "min": min_score,
                "std": float(np.std(profile)) if len(profile) else 0.0,
            },
            "high_score_regions": regions,
            "high_score_threshold": threshold,
        }
        results.append(result)

        print(
            f"  [{i + 1}/{len(sequences)}] {seq_id}: length={length}, "
            f"mean={mean_score:.3f}, max={max_score:.3f}, high_regions={len(regions)}"
        )

    print(f"\nWriting JSONL results to {output_path}")
    with open(output_path, "w", encoding="utf-8") as f:
        for result in results:
            f.write(json.dumps(result, ensure_ascii=False) + "\n")

    if args.csv:
        csv_path = Path(args.csv)
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        seq_map = {s["id"]: s["sequence"] for s in sequences}
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "sequence", "pssi_16d", "pssi_mean"])
            writer.writeheader()
            for result in results:
                writer.writerow(
                    {
                        "id": result["id"],
                        "sequence": seq_map[result["id"]],
                        "pssi_16d": json.dumps(result["pssi_16d"]),
                        "pssi_mean": result["pssi_mean"],
                    }
                )
        print(f"Saved CSV summary to {csv_path}")

    print(f"\nDone! Processed {len(results)} sequence(s).")


if __name__ == "__main__":
    main()
