from pathlib import Path

from libs.ir.validator import validate_json_file


def test_example_evidence_pack_validates() -> None:
    root = Path(__file__).resolve().parents[2]
    validate_json_file(
        root / "schemas/examples/evidence_pack.example.json",
        root / "schemas/evidence_pack.schema.json",
    )
