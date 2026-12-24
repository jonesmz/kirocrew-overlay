"""Who imports a module, and which names they take from it.

usage: importers.py <src-root containing kiro_crew/> <module> [<module> ...]
  module is dotted, e.g. kiro_crew.browser_harness.chromium
Prints, per target, each importing file outside the target and the names it uses
(from-imports, plus attribute uses of a module alias). Test files are skipped.
"""
import ast
import os
import sys

ROOT = sys.argv[1]
TARGETS = sys.argv[2:]


def modname(path):
    rel = os.path.relpath(path, ROOT)[:-3].replace(os.sep, ".")
    return rel[:-9] if rel.endswith(".__init__") else rel


def resolve(cur, level, mod):
    if level == 0:
        return mod
    parts = cur.split(".")
    is_pkg = False
    base = parts[: len(parts) - level + (1 if is_pkg else 0)]
    return ".".join(base + ([mod] if mod else []))


files = []
for d, _, fs in os.walk(os.path.join(ROOT, "kiro_crew")):
    if "/tests" in d or "/test" in d.replace(ROOT, ""):
        continue
    for f in fs:
        if f.endswith(".py") and not f.startswith("test_"):
            files.append(os.path.join(d, f))

uses = {t: {} for t in TARGETS}
for path in files:
    cur = modname(path)
    try:
        tree = ast.parse(open(path, encoding="utf-8").read())
    except SyntaxError:
        continue
    pkg_init = path.endswith("__init__.py")
    aliases = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            lvl = node.level
            base_parts = cur.split(".")
            if lvl:
                keep = len(base_parts) - lvl + (1 if pkg_init else 0)
                base = ".".join(base_parts[:keep])
                mod = base + ("." + node.module if node.module else "")
            else:
                mod = node.module or ""
            for a in node.names:
                full = mod + "." + a.name
                for t in TARGETS:
                    if cur == t or cur.startswith(t + "."):
                        continue
                    if mod == t:
                        uses[t].setdefault(cur, set()).add(a.name)
                    elif full == t:
                        aliases[a.asname or a.name] = t
                        uses[t].setdefault(cur, set())
        elif isinstance(node, ast.Import):
            for a in node.names:
                for t in TARGETS:
                    if cur == t or cur.startswith(t + "."):
                        continue
                    if a.name == t:
                        aliases[a.asname or a.name] = t
                        uses[t].setdefault(cur, set())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            t = aliases.get(node.value.id)
            if t:
                uses[t].setdefault(cur, set()).add(node.attr)

for t in TARGETS:
    print("==", t)
    allnames = set()
    for m, names in sorted(uses[t].items()):
        allnames |= names
        print("   ", m, sorted(names))
    print("   NAMES:", sorted(allnames))
