from __future__ import annotations

import json
from pathlib import Path


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    raw_root = project_root / "datasets" / "raw"

    updated_files: list[Path] = []

    for case_dir in sorted(raw_root.glob("CASE_*")):
        meta_path = case_dir / "case_meta.json"
        if not meta_path.exists():
            continue

        data = json.loads(meta_path.read_text(encoding="utf-8"))
        if "case_id" not in data:
            continue

        data.pop("case_id", None)
        meta_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        updated_files.append(meta_path)

    print(f"Updated {len(updated_files)} case_meta.json files:")
    for p in updated_files:
        print(f" - {p}")


if __name__ == "__main__":
    main()

