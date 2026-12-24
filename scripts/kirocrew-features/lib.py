"""Edit helpers for the Gentoo patch recipes. Every edit must match exactly once."""
import os
import shutil

ROOT = os.environ["KC_TREE"]
K = "src/kiro_crew/"
W = "website/src/"


def _p(path):
    return os.path.join(ROOT, path)


def read(path):
    with open(_p(path), encoding="utf-8") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(_p(path)), exist_ok=True)
    with open(_p(path), "w", encoding="utf-8") as f:
        f.write(text)


def edit(path, old, new, count=1):
    s = read(path)
    n = s.count(old)
    if n != count:
        raise SystemExit(f"{path}: expected {count} match(es), found {n}:\n{old}")
    write(path, s.replace(old, new))


def delete(path):
    """Record *path* for the ebuild to remove (the patch carries edits only)."""
    if not os.path.exists(_p(path)):
        raise SystemExit(f"{path}: nothing to delete")
    with open(os.environ["KC_DELETES"], "a", encoding="utf-8") as f:
        f.write(path + "\n")


def short_circuit(path, func, stmt, *, cls=None):
    """Insert *stmt* (one or more lines, no indent) as the first statement of *func*.

    *func* is a top-level function, or a method of top-level class *cls*. The
    statement goes after the docstring, so the rest of the body is unreachable.
    """
    import ast

    src = read(path)
    tree = ast.parse(src)
    scope = tree.body
    if cls is not None:
        scope = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls).body
    matches = [
        n for n in scope
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == func
    ]
    if len(matches) != 1:
        raise SystemExit(f"{path}: expected one def {func}, found {len(matches)}")
    node = matches[0]
    first = node.body[0]
    has_doc = (
        isinstance(first, ast.Expr)
        and isinstance(getattr(first, "value", None), ast.Constant)
        and isinstance(first.value.value, str)
    )
    lines = src.splitlines(keepends=True)
    if has_doc:
        at = first.end_lineno  # insert after the docstring's last line
        indent = " " * first.col_offset
    else:
        at = first.lineno - 1
        indent = " " * first.col_offset
    block = "".join(indent + ln + "\n" for ln in stmt.splitlines())
    lines.insert(at, block)
    write(path, "".join(lines))


def replace(path, text):
    """Replace *path* whole: the ebuild removes upstream's file, the patch adds *text*."""
    delete(path)
    dst = os.path.join(os.environ["KC_NEWFILES"], path)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(text)


def exists(path):
    """Whether *path* is in this release (for edits only some releases need)."""
    return os.path.exists(_p(path))
