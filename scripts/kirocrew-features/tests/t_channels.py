from kiro_crew import mcp_tools
from kiro_crew.mcp_core_parts.governance import _vet_channel_governance
from kiro_crew.messaging import identity
from kiro_crew.slack.gateway_runtime.channel_lifecycle import _channel_transport_permitted

names = mcp_tools.build_tool_names()
gone = ("delete_message", "update_message", "read_slack_profile", "read_slack_history")
print("slack-only tools listed:", [n for n in gone if n in names],
      "| code_channel tools:", [n for n in names if n.startswith("code_channel")])
print("kept:", [n for n in ("send_message", "send_notification", "dismiss_notification", "file_send") if n in names])
print("dispatch read_slack_history:", str(mcp_tools.dispatch("read_slack_history", {}))[:40])
print("dispatch code_channel_rename:", str(mcp_tools.dispatch("code_channel_rename", {}))[:40])
for ch in ("slack", "discord", "telegram"):
    print(ch, "connect:", _channel_transport_permitted(ch),
          "inbound:", identity._channel_inbound_permitted_sync(ch),
          "outbound:", identity._channel_outbound_permitted_sync(ch),
          "| send_message:", _vet_channel_governance("s", ch))
