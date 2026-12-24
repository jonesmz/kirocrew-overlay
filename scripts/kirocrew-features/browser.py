"""USE=-browser: remove the agent browser (Browser Harness + Kiro's Chromium)."""
from lib import K, delete, edit, read, replace, write

BH = K + "browser_harness/"

# 1. The downloader. Every name another module imports stays, with no download
#    code, no URLs and no archive pins behind it.
replace(BH + "chromium.py", '''\
"""Gentoo: Kiro's Chromium is not part of this build (USE=-browser).

Upstream downloads a pinned Chrome for Testing build here. This stub keeps the
names other modules import; nothing in it downloads, extracts or finds a browser.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

CHROMIUM_VERSION = "none"
BUILD_FULL = "chrome"
BUILD_HEADLESS_SHELL = "chrome-headless-shell"
STAGE_DOWNLOADING = "downloading_browser"
STAGE_EXTRACTING = "extracting_browser"

ProgressCallback = Callable[[str, str], None]

_REMOVED = "browser support is not built into this package (USE=-browser)"


class ChromiumDownloadError(RuntimeError):
    """Always raised: there is nothing to download."""


class ChromiumDownloadStopped(ChromiumDownloadError):
    """Kept for callers that name it."""


@dataclass(frozen=True)
class ChromiumState:
    """What is on disk for the pinned version: never anything."""

    version: str
    platform: str | None
    present: bool
    executable: Path | None
    build: str = BUILD_FULL

    def as_dict(self) -> dict[str, object]:
        return {
            "version": self.version,
            "platform": self.platform,
            "build": self.build,
            "present": self.present,
            "executable": str(self.executable) if self.executable else None,
        }


def chromium_state(
    prefix: Path, platform: str | None = None, *, build: str | None = None
) -> ChromiumState:
    """Always absent: this build never uses a downloaded browser."""
    return ChromiumState(CHROMIUM_VERSION, platform, False, None, build or BUILD_FULL)


def download_chromium(prefix: Path, *args: object, **kwargs: object) -> ChromiumState:
    """Always refuses."""
    raise ChromiumDownloadError(_REMOVED)
''')

# 2. The installer (pip venv + Chromium). _child_env stays real: sdk_extras uses it
#    for its own, unrelated pip installs.
replace(BH + "install.py", '''\
"""Gentoo: the Browser Harness engine is not part of this build (USE=-browser).

Upstream builds a pip venv for Browser Harness and downloads Chromium here. This
stub keeps the names other modules import. It installs nothing and reports nothing
installed, whatever an earlier install left on disk.
"""

from __future__ import annotations

import os
from collections.abc import Callable, Coroutine, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from kiro_crew.browser_harness import HARNESS_VERSION, chromium

PREFIX_LEAF = "browser-harness"
LOCK_FILE = Path(__file__).with_name("requirements.lock")
MARKER_FILE = "kirocrew-harness.json"
VENV_DIR_NAME = "venv"

STAGE_PREPARING = "preparing"
STAGE_CREATING_VENV = "creating_venv"
STAGE_INSTALLING_HARNESS = "installing_harness"
STAGE_FINISHING = "finishing"
STAGES: tuple[str, ...] = (
    STAGE_PREPARING,
    STAGE_CREATING_VENV,
    STAGE_INSTALLING_HARNESS,
    chromium.STAGE_DOWNLOADING,
    chromium.STAGE_EXTRACTING,
    STAGE_FINISHING,
)
COMPONENT_HARNESS = "harness"
COMPONENT_CHROMIUM = "chromium"
COMPONENTS: tuple[str, ...] = (COMPONENT_HARNESS, COMPONENT_CHROMIUM)
ERROR_DETAIL_CAP = 2000

ProgressCallback = Callable[[str, str], None]

_REMOVED = "browser support is not built into this package (USE=-browser)"
_SCRUBBED_ENV_PREFIXES: tuple[str, ...] = ("PYTHON", "PIP_")


class InstallError(RuntimeError):
    """A step failed; ``detail`` is the bounded, operator-readable reason."""

    def __init__(self, stage: str, detail: str) -> None:
        super().__init__(f"{stage}: {detail}")
        self.stage = stage
        self.detail = detail[-ERROR_DETAIL_CAP:]


@dataclass(frozen=True)
class InstallState:
    """What is installed under the prefix: never anything."""

    prefix: Path
    installed: bool
    version: str | None
    python: Path | None
    chromium: chromium.ChromiumState
    error: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "installed": self.installed,
            "version": self.version,
            "wanted_version": HARNESS_VERSION,
            "prefix": str(self.prefix),
            "chromium": self.chromium.as_dict(),
            "error": self.error,
        }


def harness_prefix(home: Path) -> Path:
    return Path(home) / PREFIX_LEAF


def install_state(home: Path) -> InstallState:
    """Never installed."""
    prefix = harness_prefix(home)
    return InstallState(
        prefix=prefix,
        installed=False,
        version=None,
        python=None,
        chromium=chromium.chromium_state(prefix),
        error=_REMOVED,
    )


def harness_current(home: Path) -> bool:
    return False


def broke_after_install(home: Path) -> bool:
    return False


async def install(
    home: Path,
    progress: ProgressCallback | None = None,
    *,
    components: tuple[str, ...] = COMPONENTS,
    refresh: bool = False,
    before_clear: Callable[[], Coroutine[Any, Any, None]] | None = None,
) -> InstallState:
    """Always refuses."""
    raise InstallError(STAGE_PREPARING, _REMOVED)


def install_sync(home: Path, *args: object, **kwargs: object) -> InstallState:
    """Always refuses."""
    raise InstallError(STAGE_PREPARING, _REMOVED)


def _child_env(base: Mapping[str, str] | None = None) -> dict[str, str]:
    """The gateway's environment minus the ``PYTHON*`` and ``PIP_*`` families, plus our three.

    Unchanged from upstream: ``sdk_extras`` uses it for its own pip installs.
    """
    source = os.environ if base is None else base
    env = {k: v for k, v in source.items() if not k.upper().startswith(_SCRUBBED_ENV_PREFIXES)}
    env["PYTHONIOENCODING"] = "utf-8"
    env["PIP_NO_INPUT"] = "1"
    env["PIP_CONFIG_FILE"] = os.devnull
    return env
''')
delete(BH + "requirements.lock")

# 3. The one gate every gateway-side browser entry point asks: ops, engine start,
#    Settings install and connect, startup auto-install and repair, live card,
#    takeover, replay, quick asks, app browser views, dashboard `browse_enabled`.
edit(
    BH + "governance.py",
    '    """Whether the ceiling denies web browsing for *session_key*. Fail-closed. Blocking."""\n',
    '    """Whether the ceiling denies web browsing for *session_key*. Fail-closed. Blocking."""\n'
    "    # Gentoo: built without USE=browser. Browsing is always denied.\n"
    "    return True\n",
)

# 4. The agent tool: not listed in tools/list, not dispatched. Its handler and
#    catalogue modules have no other importers.
edit(
    K + "mcp_tools/__init__.py",
    '    "workflows",\n    "browser",\n    "server_request",\n',
    '    "workflows",\n    "server_request",\n',
)
delete(K + "mcp_tools/browser.py")
delete(K + "mcp_tools/catalog/browser.py")

# 5. The agent's instructions: the system prompt's Browser section is always the
#    short note, and the browsing skill goes.
edit(
    K + "context_assembly/agent_spec.py",
    "        available = _live_browser_gate() if browser is None else browser\n",
    "        available = False  # Gentoo: built without USE=browser\n",
)
s = read(K + "context_assembly/sections.py")
a = s.index("_BROWSER_UNAVAILABLE = (\n")
end = '    "you drive a page."\n)\n'
b = s.index(end, a) + len(end)
write(K + "context_assembly/sections.py", s[:a] + (
    "_BROWSER_UNAVAILABLE = (\n"
    '    "## Browser\\n"\n'
    '    "\\n"\n'
    '    "Not available: this installation was built without a browser. Read pages with\\n"\n'
    '    "`web_fetch` / `web_search`. The `web-preview` marker still shows a local dev server\\n"\n'
    '    "in the dashboard\'s Preview tab and needs no browser engine: read the `web-preview`\\n"\n'
    '    "skill first."\n'
    ")\n"
) + s[b:])
delete(K + "builtin_skills/web-browse")
delete(K + "builtin_skills/browser-auth")
