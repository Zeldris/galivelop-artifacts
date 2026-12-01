"""Generate docs/namespaces.md (Spanish) from gart/namespaces.json (gart-H11, invariant 12).

Usage: python3 scripts/namespaces_page.py [--check]. Without options it writes the page. With `--check` it writes
nothing: it exits 1 and says on stderr why when the page is missing or differs from what the table produces.
Standard library only.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / "gart" / "namespaces.json"
PAGE = ROOT / "docs" / "namespaces.md"


def render(table: dict) -> str:
    lines = [
        "# Namespaces",
        "",
        "<!-- Generado por scripts/namespaces_page.py desde gart/namespaces.json; no se edita a mano. -->",
        "",
        "Cada repo solo publica esquemas de su namespace (inv. 12). Un `KindId` es `<namespace>.<nombre>/<versión>`.",
        "",
        "| Namespace | Repo | Descripción |",
        "|---|---|---|",
    ]
    for ns in sorted(table["namespaces"]):
        row = table["namespaces"][ns]
        lines.append(f"| `{ns}` | `{row['repo']}` | {row['description']['es']} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if argv not in ([], ["--check"]):
        print("usage: namespaces_page.py [--check]", file=sys.stderr)
        return 2
    text = render(json.loads(TABLE.read_text(encoding="utf-8")))
    if argv:
        try:
            current = PAGE.read_text(encoding="utf-8")
        except OSError:
            print(f"{PAGE.relative_to(ROOT)} is missing: run python3 scripts/namespaces_page.py", file=sys.stderr)
            return 1
        if current != text:
            print(
                f"{PAGE.relative_to(ROOT)} is out of date with gart/namespaces.json: "
                "run python3 scripts/namespaces_page.py",
                file=sys.stderr,
            )
            return 1
        return 0
    PAGE.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
