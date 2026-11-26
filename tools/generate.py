"""Generate Python class skeletons from the editable class model."""
import json
from pathlib import Path
import sys

MODEL = Path(__file__).resolve().parents[1] / "models" / "design.json"


def main() -> None:
    classes = json.loads(MODEL.read_text(encoding="utf-8"))
    lines = [
        "from __future__ import annotations", "",
        "from abc import ABC, abstractmethod",
        "from dataclasses import dataclass, field",
        "from datetime import date",
    ]
    for name, spec in classes.items():
        base = spec.get("base", "ABC" if spec.get("abstract") else "")
        bases = f"({base})" if base else ""
        lines.extend(["", "", "@dataclass", f"class {name}{bases}:"])
        lines.extend(f"    {attribute}" for attribute in spec.get("fields", []))
        for method in spec.get("methods", []):
            lines.append("")
            if spec.get("abstract"):
                lines.append("    @abstractmethod")
            lines.extend([f"    def {method}:", "        raise NotImplementedError"])
    sys.stdout.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
