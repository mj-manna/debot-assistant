# debot

IoT practice robot — runs on your PC first, with a modular layout for Bangla voice, vision, and networked robot body later.

## Run

```bash
cd /home/aetherix-01/Documents/object/debot-v1
source .venv/bin/activate
pip install -e .
python -m debot
```

Or:

```bash
./scripts/run.sh
```

Optional: `debot --debug` or `python -m debot --debug`

On first run (with voice deps installed), debot speaks a **Bangla welcome** and the avatar mouth animates. Disable with `DEBOT_SPEAK_WELCOME=0`. Edit text in `src/debot/config/constants.py` → `WELCOME_MESSAGE_BN`.

### Bangla voice commands

```bash
pip install -r requirements/audio.txt   # whisper, sounddevice
pip install -r requirements/voice.txt   # edge-tts, pygame
```

Press **Space** or **L**: record ~4s → Whisper (Bangla) → parse → move/speak reply.

Example phrases: `সামনে যাও`, `পিছনে যাও`, `বামে যাও`, `ডানে যাও`, `থামো`, `নমস্কার`

Edit all Bangla lines in [`locale/bn/`](locale/bn/) — `commands.json`, `responses.json`, `system.json`, `status.json`. Multiple variants = more natural, less robotic.

Env: `DEBOT_WHISPER_MODEL=base`, `DEBOT_LISTEN_SECONDS=4`

**Avatar test keys** (until voice is wired): arrow keys / `WASD` hold to move, `L` listen, `T` think, `S` speak, `H` happy, `C` confused, `I` idle.

## Folder map

| Path | Purpose |
|------|---------|
| `src/debot/config/` | Constants and settings |
| `src/debot/core/` | App lifecycle and logging |
| `src/debot/ui/` | Main window + avatar animation |
| `src/debot/ui/avatar/` | Robot states, event bus, canvas animator |
| `assets/robot/` | Sprite manifest for future PNG clips |
| `src/debot/audio/` | Mic, STT (Bangla) — future |
| `src/debot/vision/` | Camera, OpenCV — future |
| `src/debot/commands/` | Bangla phrase → action — future |
| `src/debot/robot/backends/` | Local vs network motor control — future |
| `src/debot/api/` | FastAPI / WebSocket — future |
| `requirements/` | Split deps: `base`, `ui`, `vision`, `audio`, `voice`, `api` |
| `data/` | Runtime output (gitignored) |

Install feature groups when needed:

```bash
pip install -r requirements/vision.txt
pip install -r requirements/audio.txt
pip install -r requirements/voice.txt   # Bangla TTS on startup (edge-tts + pygame)
pip install -r requirements/api.txt
```

## Extension rules

- New feature → new module under `src/debot/<area>/`, not a new top-level script.
- New robot link → new file under `robot/backends/`.
- New UI → new file under `ui/`.
- Keep files small (~150 lines); split before they grow.

## Tests

```bash
pip install pytest
pytest
```

## System notes (Ubuntu)

| Problem | Fix |
|---------|-----|
| Window won't open | `sudo apt install python3-tk` |
| `PortAudio library not found` (mic / listen) | `sudo apt install libportaudio2` |

After installing system packages, restart the app.
