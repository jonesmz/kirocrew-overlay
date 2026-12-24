"""USE=-computer-use: remove desktop control (the kirocrew-computer server and cua-driver)."""
from lib import K, delete, edit, read, replace, write

CU = K + "computer_use/"

# 1. The download source: no release URL, no archive pins, no asset for any OS.
replace(CU + "driver_runtime/pin.py", '''\
"""Gentoo: the upstream desktop driver is not part of this build (USE=-computer-use).

Upstream pins a ``cua-driver`` release archive per OS here, which the gateway
downloads from GitHub. This stub keeps the names other modules import and pins
nothing, so there is nothing to download.
"""

from __future__ import annotations

from dataclasses import dataclass

DRIVER_VERSION = "none"
RELEASE_TAG = ""
RELEASE_BASE_URL = ""

OS_LINUX = "linux"
OS_MACOS = "macos"
OS_WINDOWS = "windows"
ARCH_X86_64 = "x86_64"
ARCH_ARM64 = "arm64"


@dataclass(frozen=True)
class PinnedAsset:
    """Kept for type references; no instance exists."""

    os: str
    arch: str
    name: str
    size: int
    sha256: str
    binary: str
    binary_sha256: str = ""

    @property
    def url(self) -> str:
        return ""

    @property
    def is_zip(self) -> bool:
        return self.name.endswith(".zip")


ASSETS: dict[tuple[str, str], PinnedAsset] = {}

_MACHINE_ALIASES: dict[str, str] = {
    "x86_64": ARCH_X86_64,
    "amd64": ARCH_X86_64,
    "x64": ARCH_X86_64,
    "aarch64": ARCH_ARM64,
    "arm64": ARCH_ARM64,
}


def normalize_arch(machine: str) -> str:
    return _MACHINE_ALIASES.get((machine or "").strip().lower(), "")


def asset_for(os_id: str, machine: "str | None" = None) -> "PinnedAsset | None":
    """Always ``None``: no driver archive is pinned."""
    return None


__all__ = [
    "ARCH_ARM64",
    "ARCH_X86_64",
    "ASSETS",
    "DRIVER_VERSION",
    "OS_LINUX",
    "OS_MACOS",
    "OS_WINDOWS",
    "PinnedAsset",
    "RELEASE_BASE_URL",
    "RELEASE_TAG",
    "asset_for",
    "normalize_arch",
]
''')

# 2. The installer refuses before it takes the progress lock or touches anything.
edit(
    CU + "driver_runtime/install.py",
    '    """Download, verify and install the pinned driver. Raises :class:`InstallError`."""\n',
    '    """Download, verify and install the pinned driver. Raises :class:`InstallError`."""\n'
    "    # Gentoo: built without USE=computer-use. Never download a driver.\n"
    "    raise InstallError(\n"
    '        STAGE_PREPARING, "desktop control is not built into this package (USE=-computer-use)"\n'
    "    )\n",
)

# 3. The keystone. is_enabled() is what the agent spec asks before it mounts
#    kirocrew-computer, what the server asks before it lists tools and what the
#    dispatcher asks before it runs one; locked_by_policy() makes the dashboard's
#    enable answer 409, and locked_by_edition() says the build, not a policy, does it.
edit(
    CU + "enable_state.py",
    "    data = load_state() if state is None else state\n"
    "    return data.get(STATE_KEY_ENABLED) is True and not locked_by_policy(audit_tool=audit_tool)\n",
    "    # Gentoo: built without USE=computer-use. Desktop control is never on.\n"
    "    return False\n",
)
edit(
    CU + "enable_state.py",
    "    from kiro_crew.edition_locks import policy_permits\n\n"
    "    return not policy_permits(_GOVERNANCE_SCOPE, audit_tool=audit_tool)\n",
    "    # Gentoo: built without USE=computer-use.\n"
    "    return True\n",
)
edit(
    CU + "enable_state.py",
    "    from kiro_crew.edition_locks import locked_by_edition as scope_locked_by_edition\n\n"
    "    return scope_locked_by_edition(_GOVERNANCE_SCOPE)\n",
    "    # Gentoo: built without USE=computer-use.\n"
    "    return True\n",
)

# 4. The agent's instructions.
s = read(K + "context_assembly/sections.py")
a = s.index("_COMPUTER_USE_UNAVAILABLE = (\n")
end = '    "before your first call."\n)\n'
b = s.index(end, a) + len(end)
write(K + "context_assembly/sections.py", s[:a] + (
    "_COMPUTER_USE_UNAVAILABLE = (\n"
    '    "## Computer Use (native desktop apps)\\n"\n'
    '    "\\n"\n'
    '    "Not available: this installation was built without desktop control, so there are\\n"\n'
    '    "no `computer_*` tools."\n'
    ")\n"
) + s[b:])
delete(K + "builtin_skills/computer-use")
