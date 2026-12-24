import asyncio
import json
import os
from pathlib import Path

home = Path(os.environ["HOME"]) / ".kiro/crew"
home.mkdir(parents=True, exist_ok=True)
(home / "config.json").write_text(json.dumps({"stt": {"enabled": True, "provider": "local"}}))

from kiro_crew.config.loader import KiroCrewConfig
from kiro_crew.dashboard import chat_voice
from kiro_crew.stt import decoder, models

print("config asks stt:", True, "| stt.enabled:", KiroCrewConfig.load().stt.enabled)
m = models.resolve(models.DEFAULT_MODEL)
for name, fn in (("model download", lambda: models._download_blocking(m)),
                 ("decoder download", lambda: decoder._download_into(decoder.artifact_for(), Path(os.environ["HOME"]) / "x"))):
    try:
        fn()
        print(name, "NOT REFUSED")
    except Exception as e:  # noqa: BLE001
        print(name, "refused:", type(e).__name__, e)
print("decoder autofetch:", asyncio.run(decoder.maybe_autofetch()))
r = asyncio.run(chat_voice.api_voice_synthesize(None))
print("synthesize:", r.status, r.body.decode()[:90])
