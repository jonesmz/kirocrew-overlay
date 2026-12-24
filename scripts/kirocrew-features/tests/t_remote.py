import json
import os
from pathlib import Path

home = Path(os.environ["HOME"]) / ".kiro/crew"
home.mkdir(parents=True, exist_ok=True)
(home / "config.json").write_text(json.dumps({
    "tunnel": {"relay_enabled": True, "enabled": True},
    "instances": {"enabled": True, "crew_reads_enabled": True, "pane_relay": True},
    "dashboard": {"tailscale": {"enabled": True}},
}))

from kiro_crew import edition_locks, mcp_tools
from kiro_crew.config.loader import KiroCrewConfig
from kiro_crew.connected_computers import flag
from kiro_crew.dashboard import tailnet, tailnet_serve
from kiro_crew.dashboard.handlers import mobile_connect
from kiro_crew.remote_control import hosting
from kiro_crew.shared_crew import preview

cfg = KiroCrewConfig.load()
print("config asks relay:", cfg.tunnel.relay_enabled, "| relay_requested:", hosting.relay_requested(cfg.tunnel),
      "| relay_selected:", edition_locks.relay_selected(cfg))
print("tunnel lock:", edition_locks.local_enable_locked("tunnel"), "| locked_controls:", edition_locks.locked_controls(),
      "| tunnel.relay_enabled path locked:", edition_locks.config_path_locked("tunnel.relay_enabled"))
print("instances:", cfg.instances.enabled, cfg.instances.crew_reads_enabled, cfg.instances.pane_relay)
print("tailnet policy_off:", tailnet.policy_off(), "| publish:", tailnet_serve.publish(5476).code)
print("phone methods:", mobile_connect._governed_methods(), "| mint:", mobile_connect.mint_denied_reason("login_link"))
print("shared crew:", preview.preview_enabled(), "| connected computers:", flag.remote_enabled(), flag.local_enabled(),
      flag.remote_refusal())
tools = {t["name"]: t for t in mcp_tools.build_tool_list()}
crew_args = [n for n, t in tools.items() if "crew" in t.get("inputSchema", {}).get("properties", {})]
print("tools with a crew argument:", crew_args)
