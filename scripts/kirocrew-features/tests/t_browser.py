import os
import asyncio
from pathlib import Path

from kiro_crew import mcp_tools
from kiro_crew.browser_harness import chromium, install
from kiro_crew.browser_harness.governance import browse_denied
from kiro_crew.context_assembly import sections
from kiro_crew.dashboard.handlers import browser_harness_status as h

names = mcp_tools.build_tool_names()
full = [t["name"] for t in mcp_tools.build_tool_list()]
print("tools listed:", len(names), "| browser in names:", "browser" in names, "| in full list:", "browser" in full)
print("dispatch browser:", str(mcp_tools.dispatch("browser", {"op": "navigate"}))[:60])
print("browse_denied:", browse_denied(audit=False))

# An install an earlier build left on disk is ignored.
home = Path(os.environ["HOME"]) / "harness-home"
(home / "browser-harness/venv/bin").mkdir(parents=True, exist_ok=True)
(home / "browser-harness/venv/bin/python").write_text("")
(home / "browser-harness/kirocrew-harness.json").write_text('{"version": "0.1.13"}')
st = install.install_state(home)
print("install_state.installed:", st.installed, "| chromium.present:", st.chromium.present)
for fn in (lambda: chromium.download_chromium(home), lambda: install.install_sync(home),
           lambda: asyncio.run(install.install(home))):
    try:
        fn()
        print("NOT REFUSED")
    except Exception as e:  # noqa: BLE001
        print("refused:", type(e).__name__, e)
print("child_env scrubs:", "PIP_INDEX_URL" not in install._child_env({"PIP_INDEX_URL": "x", "A": "1"}))
print("prompt:", sections.browser_section("{{BROWSER_BEGIN}}\nBIG\n{{BROWSER_END}}", True)[:60].replace("\n", " | "))


class S:
    pass


print("startup auto-install:", asyncio.run(h.auto_setup_browser_harness(S())))
