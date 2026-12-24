import os
from kiro_crew import mcp_computer
from kiro_crew.agent_parts import spec_build
from kiro_crew.computer_use import enable_state
from kiro_crew.computer_use.driver_runtime import install, pin
from kiro_crew.context_assembly import sections

# An owner opt-in left on disk is ignored.
p = enable_state.computer_use_state_path()
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text('{"enabled": true}')
print("keystone on disk says enabled:", enable_state.load_state().get("enabled"))
print("is_enabled:", enable_state.is_enabled(), "| locked_by_policy:", enable_state.locked_by_policy(),
      "| locked_by_edition:", enable_state.locked_by_edition())
print("spec mounts kirocrew-computer:", spec_build._computer_use_spec_gate())
print("server lists tools:", len(mcp_computer._list_tools()))
print("linux asset:", pin.asset_for(pin.OS_LINUX), "| assets pinned:", len(pin.ASSETS))
try:
    install.install(os.environ["HOME"])
    print("NOT REFUSED")
except install.InstallError as e:
    print("install refused:", e)
print("prompt:", sections.computer_use_block(False).replace("\n", " | ")[:140])
