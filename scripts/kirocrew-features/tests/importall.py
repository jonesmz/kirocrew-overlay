"""Import every kiro_crew module; print the ones that fail, one per line, sorted."""
import importlib
import os
import sys
import traceback

root = sys.argv[1]  # the src/ dir
sys.path.insert(0, root)
fails = []
for d, dirs, files in os.walk(os.path.join(root, "kiro_crew")):
    dirs[:] = [x for x in dirs if x not in ("tests", "test", "__pycache__", "_vendor")]
    for f in files:
        if not f.endswith(".py") or f.startswith("test_") or f == "conftest.py":
            continue
        rel = os.path.relpath(os.path.join(d, f), root)[:-3].replace(os.sep, ".")
        if rel.endswith(".__init__"):
            rel = rel[: -len(".__init__")]
        try:
            importlib.import_module(rel)
        except BaseException as e:  # noqa: BLE001
            line = traceback.format_exception_only(type(e), e)[-1].strip()
            fails.append(f"{rel}: {line[:160]}")
print(f"# imported-ok={len(sys.modules)} fails={len(fails)}", file=sys.stderr)
for x in sorted(fails):
    print(x)
