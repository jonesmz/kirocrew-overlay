import os
import asyncio
import json
from pathlib import Path

from kiro_crew import mcp_tools
from kiro_crew.apps import (
    auto_update,
    builtin_adoption_apply,
    default_installs,
    manager,
    manager_records,
    official_catalog,
)
from kiro_crew.apps.registry_pipeline import checkout

# An app the owner enabled, as an earlier build left it on disk.
d = manager_records.app_dir("file-explorer")
d.mkdir(parents=True, exist_ok=True)
rec = d / manager_records.INSTALLED_META_FILENAME
rec.write_text(json.dumps({"name": "file-explorer", "version": "1.0.5", "enabled": True}))
print("on disk:", json.loads(rec.read_text())["enabled"], "| reads as enabled:", manager.is_app_enabled("file-explorer"),
      "| _read_enabled:", manager_records._read_enabled({"enabled": True}))
print("recorded value kept on write:", manager_records._gentoo_recorded_enabled("file-explorer", False))
meta = manager_records._read_installed("file-explorer")
manager_records._write_installed("file-explorer", meta)
print("after a real write, on disk:", json.loads(rec.read_text()).get("enabled"))
print("retired built-in keeps its state:", manager_records._read_enabled({"name": "projects", "enabled": True}))

for what, call in (
    ("enable", lambda: manager.enable_app("file-explorer")),
    ("install", lambda: manager.install_app(Path(os.environ["HOME"]) / "x", expected_name="x")),
    ("update", lambda: manager.update_app(Path(os.environ["HOME"]) / "x")),
    ("register", lambda: manager.register_external_app("x", "1", "X")),
):
    r = call()
    print(f"{what}: ok={r.ok} code={r.error_code}")

print("default installs:", asyncio.run(default_installs.reconcile_default_installs()))
print("adoption stage:", asyncio.run(builtin_adoption_apply.staging_loop()),
      "| apply:", asyncio.run(builtin_adoption_apply.apply_all()))
print("auto-update loop:", asyncio.run(auto_update.run_forever(None)))
print("store fetch skipped:", official_catalog.store_fetch_skipped())
print("git fetch:", asyncio.run(checkout._git_clone_or_pull("https://example.invalid/x.git", "main", Path(os.environ["HOME"]) / "x", [])))

names = mcp_tools.build_tool_names()
print("app_store_search listed:", "app_store_search" in names,
      "| dispatch:", str(mcp_tools.dispatch("app_store_search", {}))[:30])
import kiro_crew.config as cfgpkg
prompt = (Path(cfgpkg.__file__).parent / "prompt.md").read_text()
print("prompt has an Apps section:", "\n## Apps\n" in prompt)
