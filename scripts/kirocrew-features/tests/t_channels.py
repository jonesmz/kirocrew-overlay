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

# 0.17 and later: the channel host and Slack shared access's permissions tool.
try:
    from kiro_crew.channel_host import boot as host_boot
    from kiro_crew.channel_host import bot_messaging_boot
except ImportError:
    host_boot = None
if host_boot is not None:
    import asyncio

    class Orch:
        pass

    o = Orch()
    asyncio.run(host_boot.start_channel_host(o, lambda m: True))
    asyncio.run(bot_messaging_boot.start_bot_messaging(o, lambda m: True))
    print("channel host started anything:", any(k.startswith("_") and "task" in k for k in vars(o)),
          "| settled:", getattr(o, "_bot_slack_settled", None),
          "| bot messaging task:", getattr(o, "_bot_messaging_task", None))
    print("permissions listed:", "permissions" in names,
          "| dispatch:", str(mcp_tools.dispatch("permissions", {}))[:30])
