import json
import tempfile
import unittest
from pathlib import Path

from phaseflow import AminoAcidTokenizer

try:
    import torch
    from safetensors.torch import save_file
    from phaseflow import PhaseFlow, load_peptide_model
    PHASEFLOW_IMPORT_ERROR = None
except ModuleNotFoundError as exc:
    torch = None
    save_file = None
    PhaseFlow = None
    load_peptide_model = None
    PHASEFLOW_IMPORT_ERROR = exc


class TokenizerSmokeTest(unittest.TestCase):
    def test_encode_decode_sequence(self):
        tokenizer = AminoAcidTokenizer()
        tokens = tokenizer.encode_sequence("ACDE")

        self.assertEqual(tokens, [0, 1, 2, 3])
        self.assertEqual(tokenizer.decode_sequence(tokens), "ACDE")

    def test_build_input_sequence_contains_modal_markers(self):
        tokenizer = AminoAcidTokenizer()
        tokens = tokenizer.build_input_sequence("ACDE")

        self.assertEqual(tokens[0], tokenizer.SOS_ID)
        self.assertIn(tokenizer.META_ID, tokens)
        self.assertEqual(tokens[-1], tokenizer.SOM_ID)


class ModelSmokeTest(unittest.TestCase):
    @unittest.skipIf(PhaseFlow is None, f"missing model dependency: {PHASEFLOW_IMPORT_ERROR}")
    def test_small_model_initializes(self):
        model = PhaseFlow(
            dim=32,
            depth=1,
            heads=2,
            dim_head=16,
            vocab_size=32,
            phase_dim=16,
            max_seq_len=16,
            dropout=0.0,
            use_set_encoder=True,
        )

        self.assertEqual(model.phase_dim, 16)
        self.assertEqual(model.vocab_size, 32)

    @unittest.skipIf(PhaseFlow is None, f"missing model dependency: {PHASEFLOW_IMPORT_ERROR}")
    def test_load_peptide_model_safetensors_and_prefixed_dpr_checkpoint(self):
        model_cfg = {
            "dim": 32,
            "depth": 1,
            "heads": 2,
            "dim_head": 16,
            "vocab_size": 32,
            "phase_dim": 16,
            "max_seq_len": 16,
            "dropout": 0.0,
            "use_set_encoder": True,
        }
        ref = PhaseFlow(**model_cfg)
        ref_sd = {k: v.detach().cpu().clone() for k, v in ref.state_dict().items()}

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)

            # 1. Safetensors directory + PhaseFlow.from_pretrained
            sf_dir = tmp / "peptide_seq2phase"
            sf_dir.mkdir()
            (sf_dir / "config.json").write_text(json.dumps({"model": model_cfg}), encoding="utf-8")
            save_file(ref_sd, str(sf_dir / "model.safetensors"))

            loaded_sf = PhaseFlow.from_pretrained(sf_dir, device="cpu")
            for k, v in ref_sd.items():
                self.assertTrue(torch.equal(loaded_sf.state_dict()[k], v), f"mismatch on {k}")

            # 2. Legacy unified dpr_v6_checkpoint with phaseflow.* prefix
            unified_path = tmp / "PhaseFlow.pt"
            prefixed_sd = {f"phaseflow.{k}": v for k, v in ref_sd.items()}
            prefixed_sd["v6.dummy"] = torch.zeros(1)
            torch.save(
                {
                    "format": "dpr_v6_checkpoint",
                    "model_state_dict": prefixed_sd,
                    "phaseflow_raw_metadata": {"config": {"model": model_cfg}},
                },
                unified_path,
            )
            loaded_pt, cfg = load_peptide_model(unified_path, device="cpu", strict=True)
            self.assertEqual(cfg["dim"], 32)
            for k, v in ref_sd.items():
                self.assertTrue(torch.equal(loaded_pt.state_dict()[k], v), f"mismatch on {k}")

            # 3. strict=True rejects incomplete/mismatched weights
            bad_dir = tmp / "broken"
            bad_dir.mkdir()
            (bad_dir / "config.json").write_text(json.dumps({"model": model_cfg}), encoding="utf-8")
            bad_sd = {k: v for k, v in list(ref_sd.items())[:-1]}
            save_file(bad_sd, str(bad_dir / "model.safetensors"))
            with self.assertRaises(RuntimeError):
                load_peptide_model(bad_dir, device="cpu", strict=True)


if __name__ == "__main__":
    unittest.main()
