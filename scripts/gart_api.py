"""Print a compact map of the public API of the gart package.

Usage: python3 scripts/gart_api.py [MODULE...]. For each gart/*.py (all, or only the
named ones such as `schema registry`) it prints the module docstring's first line, the
public top-level functions and classes (with public methods) with signature and first
docstring line, and the tuple/frozenset constants named *CODES. It parses with ast and
never imports gart. An unknown module name exits 2 with a message on stderr.
"""

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "gart"
MAX = 160


def first(node):
    doc = ast.get_docstring(node)
    return doc.strip().splitlines()[0] if doc else ""


def line(text, node, indent=""):
    doc = first(node)
    out = indent + text + (" — " + doc if doc else "")
    return out if len(out) <= MAX else out[: MAX - 3] + "..."


def func(node, indent=""):
    kw = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
    ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
    return line(f"{kw} {node.name}({ast.unparse(node.args)}){ret}", node, indent)


def describe(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = [f"## gart/{path.name}"]
    if first(tree):
        out.append(first(tree))
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
            out.append(func(node))
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            bases = f"({', '.join(ast.unparse(b) for b in node.bases)})" if node.bases else ""
            out.append(line(f"class {node.name}{bases}", node))
            for m in node.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and (
                    not m.name.startswith("_") or m.name == "__init__"
                ):
                    out.append(func(m, "  "))
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            val = node.value
            if isinstance(val, ast.Call) and getattr(val.func, "id", "") == "frozenset" and val.args:
                val = val.args[0]
            if isinstance(val, (ast.Tuple, ast.List, ast.Set)):
                for t in targets:
                    if isinstance(t, ast.Name) and t.id.endswith("CODES"):
                        items = [e.value for e in val.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
                        out.append(f"{t.id}: {', '.join(items)}")
    return out


def main(argv):
    avail = {p.stem: p for p in sorted(ROOT.glob("*.py")) if p.name != "__main__.py"}
    names = [a.removesuffix(".py").removeprefix("gart/") for a in argv] or list(avail)
    for n in names:
        if n not in avail:
            print(f"gart_api: unknown module '{n}' (available: {', '.join(avail)})", file=sys.stderr)
            return 2
    print("\n".join(l for n in names for l in describe(avail[n])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
