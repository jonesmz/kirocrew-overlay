"""Import every kiro_crew module; print the ones that fail, one per line, sorted.

Run it with a stdin that stays open (``< <(sleep 3600)``): a few modules are
helpers the gateway starts as children, and at import they start a thread that
exits the process once stdin closes, so /dev/null ends the run silently.
"""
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
# Some modules start daemon threads at import, and interpreter shutdown can then
# abort before a redirected stdout is flushed: flush and leave at once.
sys.stdout.flush()
sys.stderr.flush()
os._exit(0)
