"""USE=-apps: remove apps (Discover, Library, installed and built-in apps)."""
import re

from lib import K, W, edit, read, short_circuit, write

A = K + "apps/"
NOTE = "# Gentoo: built without USE=apps."
MSG = "apps are not built into this package (USE=-apps)"

# 1. Every app reads as disabled. _read_enabled is "the one reading of `enabled`
#    that every app reader shares", so no app's routes, hooks, backend, agents,
#    MCP servers, crons, skills or rail row load. Disabled is upstream's ordinary
#    state: an app's data/ stays, nothing is uninstalled.
short_circuit(
    A + "manager_records.py", "_read_enabled",
    f"{NOTE} No app runs. A retired built-in whose feature moved into core (Task\n"
    "# Runner, Channels, Command Bar) keeps its recorded state: the boot cleanup carries\n"
    "# it into the setting that replaced it, and a forced False would switch that off.\n"
    "from kiro_crew.apps.builtins import _MIGRATED_BUILTINS\n\n"
    'if data.get("name") not in _MIGRATED_BUILTINS:\n'
    "    return False",
)
# ... and a record write keeps the owner's recorded choice instead of storing
# that reading, so turning USE=apps back on finds every app as it was left.
edit(
    A + "manager_records.py",
    "def _write_installed(\n",
    "def _gentoo_recorded_enabled(name: str, fallback: bool) -> bool:\n"
    '    """Gentoo: the ``enabled`` value on disk, so a write does not store USE=-apps\'s False."""\n'
    "    try:\n"
    "        raw = member_records._read_regular_no_follow(app_dir(name) / INSTALLED_META_FILENAME)\n"
    '        data = json.loads(raw.decode("utf-8")) if raw is not None else None\n'
    "    except (OSError, ValueError):\n"
    "        return fallback\n"
    '    value = data.get("enabled", True) if isinstance(data, dict) else fallback\n'
    "    return value if isinstance(value, bool) else fallback\n\n\n"
    "def _write_installed(\n",
)
short_circuit(A + "manager_records.py", "_write_installed",
              f"{NOTE}\nmeta = replace(meta, enabled=_gentoo_recorded_enabled(name, meta.enabled))")

# 2. Nothing is enabled, installed, updated or registered.
REFUSE = f'{NOTE}\nreturn AppResult(ok=False, name=name, error="{MSG}", error_code="apps_removed")'
short_circuit(A + "manager_activation.py", "enable_app", REFUSE)
REFUSE_SOURCE = REFUSE.replace("name=name", 'name=expected_name or ""')
short_circuit(A + "manager_install.py", "install_app", REFUSE_SOURCE)
short_circuit(A + "manager_install.py", "update_app", REFUSE_SOURCE)
short_circuit(A + "manager_external.py", "register_external_app", REFUSE)

# 3. Nothing is downloaded: the default installs, former built-in adoption (fetch
#    and boot-time swap), app auto-update, the store catalog, and the one git
#    fetch every registry index, install and adoption clone goes through.
short_circuit(A + "default_installs.py", "reconcile_default_installs", f"{NOTE}\nreturn {{}}")
short_circuit(A + "builtin_adoption_apply.py", "staging_loop", f"{NOTE}\nreturn None")
short_circuit(A + "builtin_adoption_apply.py", "apply_all", f"{NOTE}\nreturn {{}}")
short_circuit(A + "auto_update.py", "run_forever", f"{NOTE}\nreturn None")
short_circuit(A + "official_catalog.py", "store_fetch_skipped", f"{NOTE}\nreturn True")
short_circuit(A + "registry_pipeline/checkout.py", "_git_clone_or_pull",
              f'{NOTE}\nreturn {{"ok": False, "error": "{MSG}"}}')

# 4. The agent's app tools and its instructions about apps.
short_circuit(K + "mcp_tools/catalog/app_store.py", "schemas", f"{NOTE}\nreturn []")
edit(K + "mcp_tools/app_store.py", '    "app_store_search": app_store_search,\n', "")
short_circuit(K + "mcp_tools/catalog/app_tools.py", "schemas", f"{NOTE}\nreturn []")
short_circuit(K + "mcp_tools/catalog/app_tools.py", "advertised", f"{NOTE}\nreturn []")
p = K + "config/prompt.md"
s = read(p)
a = s.index("## Apps\n")
b = s.index("\n## ", a + 1) + 1
write(p, s[:a] + s[b:])

# 5. The dashboard: no Discover or Library row, page or palette entry. The routes
#    stay registered (their lazy pages would otherwise be unused) and redirect home.
nav = W + "shell/nav/navRail.tsx"
s = read(nav)
imports = list(re.finditer(r"^import .*\n", s, re.M))
s = s[: imports[-1].end()] + "\n// Gentoo: built without USE=apps.\nconst GENTOO_APPS = false\n" + s[imports[-1].end():]
row = re.compile(r'^(?P<i>[ \t]*)<NavItem\n(?:(?P=i)[ \t]+.*\n)*?(?P=i)/>\n', re.M)
hits = 0


def wrap(m):
    # Library rows are JSX children: wrap each in its own condition.
    global hits
    if 'navId="apps-library"\n' not in m.group(0):
        return m.group(0)
    hits += 1
    i = m.group("i")
    return f"{i}{{GENTOO_APPS && (\n{m.group(0)}{i})}}\n"


s = row.sub(wrap, s)
if hits != 2:
    raise SystemExit(f"{nav}: expected 2 Library rows, wrapped {hits}")
# Discover rows already sit inside {discoverInRail && (...)}: add to that condition.
n = s.count("{discoverInRail && (\n")
if n != 2:
    raise SystemExit(f"{nav}: expected 2 Discover conditions, found {n}")
s = s.replace("{discoverInRail && (\n", "{GENTOO_APPS && discoverInRail && (\n")
write(nav, s)

app = W + "App.tsx"
s = read(app)
imports = list(re.finditer(r"^import .*\n", s, re.M))
s = s[: imports[-1].end()] + "\n// Gentoo: built without USE=apps.\nconst GENTOO_APPS = false\n" + s[imports[-1].end():]
route = re.compile(r'(<Route path="/apps[^"]*" element=\{)(.*)(\} />)$', re.M)
s, n = route.subn(lambda m: f'{m.group(1)}GENTOO_APPS ? {m.group(2)} : <Navigate to="/" replace />{m.group(3)}', s)
if n < 3:
    raise SystemExit(f"{app}: expected the /apps routes, found {n}")
write(app, s)

# The palette skips the two pages. Their entries stay in pagesData.ts: the
# build's UI index check resolves the Library page's locations through them.
edit(
    W + "components/commandPalette/providers/pagesProvider.ts",
    "  for (const p of EXTRA_PAGES) {\n",
    "  for (const p of EXTRA_PAGES) {\n"
    "    // Gentoo: built without USE=apps.\n"
    "    if (p.key === 'apps' || p.key === 'apps-library') continue\n",
)
