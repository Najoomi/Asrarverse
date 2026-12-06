# Asrarverse studio (backup)
Rebuilt 6 Dec 2026 after the cloud workspace was reset. Everything needed to make videos lives here so a reset can't wipe it.
- `etts.py` edge-tts Urdu voice (ur-PK-AsadNeural), proxy CA patch
- `anime_gen.py` SD1.5 AAM AnyLora + LCM (6 steps) anime stills
- `compose.py` Shorts (1080x1920) and long (1920x1080) composer: voice → Ken Burns clips + overlays → concat → `music.py`
- `music.py` synthesised pad/plucks bed, ducked, loudnorm −14
- `specs/` episode/Short specs · `docs/` plan + log
Setup: `pip install --break-system-packages edge-tts faster-whisper soundfile pillow numpy diffusers transformers accelerate peft safetensors && pip install --break-system-packages torch --index-url https://download.pytorch.org/whl/cpu`
