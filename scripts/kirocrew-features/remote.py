"""USE=-remote: remove remote access (Remote Crew, Remote Control, phone/tailnet, Shared Crew)."""
from lib import K, delete, edit

MSG = "remote access is not built into this package (USE=-remote)"

# 1. Remote Control (the Kiro relay, host and viewer legs) and the generic tunnel.
#    The LTS edition already has one lock for exactly this, "tunnel": "no tunnel or
#    relay is started, and the relay viewer stays off". Hold it on in every edition.
edit(
    K + "edition_locks.py",
    "    reason = UNKEYED_LOCKS[control]\n    from kiro_crew.edition import is_lts\n\n    if not is_lts():\n",
    "    reason = UNKEYED_LOCKS[control]\n    from kiro_crew.edition import is_lts\n\n"
    "    if control in GENTOO_LOCKS:\n"
    "        return True\n"
    "    if not is_lts():\n",
)
edit(
    K + "edition_locks.py",
    '#: config.json path -> the control whose lock makes that local value inert.\n',
    "#: Gentoo: controls this build locks in every edition (USE=-remote).\n"
    'GENTOO_LOCKS: frozenset[str] = frozenset({"tunnel"})\n\n'
    '#: config.json path -> the control whose lock makes that local value inert.\n',
)
edit(
    K + "edition_locks.py",
    "    return tuple(sorted(UNKEYED_LOCKS)) if is_lts() else ()\n",
    "    return tuple(sorted(UNKEYED_LOCKS)) if is_lts() else tuple(sorted(GENTOO_LOCKS))\n",
)
edit(
    K + "edition_locks.py",
    "    return (path in CONFIG_PATH_LOCKS or in_previews) and is_lts()\n",
    "    if CONFIG_PATH_LOCKS.get(path) in GENTOO_LOCKS:\n"
    "        return True\n"
    "    return (path in CONFIG_PATH_LOCKS or in_previews) and is_lts()\n",
)
# What config asks for: never the relay, whatever tunnel.relay_enabled or the
# Crew's sign-in says (upstream turns it on by default for a personal sign-in).
edit(
    K + "remote_control/hosting.py",
    '    value = getattr(tunnel, "relay_enabled", False)\n    if value is True:\n',
    "    # Gentoo: built without USE=remote. Never host through the relay.\n"
    "    return False\n"
    '    value = getattr(tunnel, "relay_enabled", False)\n    if value is True:\n',
)

# 2. Remote Crew (SSH / SSM tunnels to other instances), its crew reads and pane
#    relay. Every reader takes these from the config builder.
edit(
    K + "config/section_builders.py",
    '        enabled=bool(section.get("enabled")),\n'
    '        crew_reads_enabled=bool(section.get("crew_reads_enabled")),\n'
    '        pane_relay=bool(section.get("pane_relay")),\n',
    "        # Gentoo: built without USE=remote.\n"
    "        enabled=False,\n"
    "        crew_reads_enabled=False,\n"
    "        pane_relay=False,\n",
)
# The agent's session tools lose their `crew` (remote crew) argument.
edit(
    K + "mcp_tools/catalog/sessions.py",
    "def schemas() -> list[dict[str, Any]]:\n",
    "def schemas() -> list[dict[str, Any]]:\n"
    '    """Upstream\'s descriptors without the remote-crew `crew` argument (Gentoo, USE=-remote)."""\n'
    "    tools = _upstream_schemas()\n"
    "    for tool in tools:\n"
    '        tool.get("inputSchema", {}).get("properties", {}).pop("crew", None)\n'
    "    return tools\n\n\n"
    "def _upstream_schemas() -> list[dict[str, Any]]:\n",
)
delete(K + "builtin_skills/remote-crew-microvm")

# 3. Tailnet access: one policy boolean that publishing (`tailscale serve`), origin
#    derivation and its recovery, and `kirocrew tailnet up` all ask.
edit(
    K + "dashboard/tailnet.py",
    "def policy_off(*, audit_tool: str = \"\") -> bool:\n",
    "def policy_off(*, audit_tool: str = \"\") -> bool:  # noqa: ARG001\n"
    "    # Gentoo: built without USE=remote. Tailnet access is always off.\n"
    "    return True\n\n\n"
    "def _upstream_policy_off(*, audit_tool: str = \"\") -> bool:\n",
)

# 4. "Connect your phone": the method list behind the sidebar row (empty hides
#    it) and the one check both credential mints (QR, sign-in link) run.
edit(
    K + "dashboard/handlers/mobile_connect.py",
    "def _governed_methods() -> list[dict[str, str]]:\n",
    "def _governed_methods() -> list[dict[str, str]]:\n"
    "    # Gentoo: built without USE=remote. No way to connect a phone is offered.\n"
    "    return []\n\n\n"
    "def _upstream_governed_methods() -> list[dict[str, str]]:\n",
)
edit(
    K + "dashboard/handlers/mobile_connect.py",
    "def mint_denied_reason(method_id: str) -> str:\n",
    "def mint_denied_reason(method_id: str) -> str:  # noqa: ARG001\n"
    "    # Gentoo: built without USE=remote. Never mint a phone credential.\n"
    f'    return "{MSG}"\n\n\n'
    "def _upstream_mint_denied_reason(method_id: str) -> str:\n",
)

# 5. Shared Crew (teammates reach this Crew over the relay or the tailnet) and
#    connected computers (which ride the Remote Crew SSH forward).
edit(
    K + "shared_crew/preview.py",
    "    return env_override() or snapshot_at_start()\n",
    "    # Gentoo: built without USE=remote. Shared Crew never runs.\n"
    "    return False\n",
)
edit(
    K + "connected_computers/flag.py",
    '    """New work is admitted only by an authoritative enabled switch."""\n'
    "    return local_switch(cfg) is True\n",
    '    """New work is admitted only by an authoritative enabled switch."""\n'
    "    return False  # Gentoo: built without USE=remote\n",
)
edit(
    K + "connected_computers/flag.py",
    "    For the connector socket's request path (its token-auth exemption and its\n"
    "    route), which runs on the event loop and so never reads the config file.\n"
    '    """\n',
    "    For the connector socket's request path (its token-auth exemption and its\n"
    "    route), which runs on the event loop and so never reads the config file.\n"
    '    """\n'
    "    return False  # Gentoo: built without USE=remote\n",
)
