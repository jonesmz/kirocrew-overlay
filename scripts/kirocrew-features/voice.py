"""USE=-voice: remove speech-to-text (dictation) and text-to-speech (read aloud)."""
from lib import K, W, edit, short_circuit

NOTE = "# Gentoo: built without USE=voice."
MSG = "voice is not built into this package (USE=-voice)"

# 1. Speech-to-text. Every reader takes stt.enabled from the config builder: the
#    dictation socket (/api/ws/stt) refuses, the boot-time model prewarm and the
#    decoder autofetch are skipped, and the Slack/attachment transcriber is off.
edit(
    K + "config/section_builders.py",
    '        enabled=section.read("enabled", _safe_bool),\n'
    "        # The raw value, not ``section.get``: an ABSENT key must reach the\n",
    "        enabled=False,  # Gentoo: built without USE=voice\n"
    "        # The raw value, not ``section.get``: an ABSENT key must reach the\n",
)
# The two downloads (the whisper.cpp model and the decoder) refuse outright.
short_circuit(K + "stt/models.py", "_download_blocking",
              f'{NOTE} Never download a speech model.\nraise ModelDownloadError("{MSG}")')
short_circuit(K + "stt/decoder.py", "_download_into",
              f'{NOTE} Never download a decoder.\nraise ModelDownloadError("{MSG}")')
short_circuit(K + "stt/decoder.py", "maybe_autofetch", f"{NOTE}\nreturn None")

# 2. Text-to-speech: the dashboard's read-aloud endpoint refuses.
short_circuit(
    K + "dashboard/chat_voice.py", "api_voice_synthesize",
    f'{NOTE}\nreturn web.json_response({{"error": "{MSG}", "code": "voice_removed"}}, status=404)',
)

# 3. The dashboard behaves as on a browser that cannot record: no microphone,
#    hold-to-talk bar, push-to-talk shortcut, comment dictation or voice tip.
edit(
    W + "hooks/useVoiceInput.ts",
    "export const voiceInputSupported =\n  typeof navigator !== 'undefined' &&\n",
    "export const voiceInputSupported: boolean =\n"
    "  false && // Gentoo: built without USE=voice\n"
    "  typeof navigator !== 'undefined' &&\n",
)
# No "Read aloud" item on a reply.
edit(
    W + "pages/chat/AssistantMessage.tsx",
    "  const hasSpeak = !!onSpeak && text.trim().length > 0\n",
    "  const hasSpeak = false && !!onSpeak && text.trim().length > 0 // Gentoo: built without USE=voice\n",
)
