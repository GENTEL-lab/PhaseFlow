"""Short-peptide sequence-to-phase modeling components."""

__all__ = ["AminoAcidTokenizer", "PhaseDataset", "PhaseFlow", "load_peptide_model"]


def __getattr__(name: str):
    if name == "AminoAcidTokenizer":
        from .tokenizer import AminoAcidTokenizer

        return AminoAcidTokenizer
    if name == "PhaseDataset":
        from .data import PhaseDataset

        return PhaseDataset
    if name == "PhaseFlow":
        from .model import PhaseFlow

        return PhaseFlow
    if name == "load_peptide_model":
        from .utils import load_peptide_model

        return load_peptide_model
    raise AttributeError(f"module 'phaseflow.peptide' has no attribute {name!r}")
