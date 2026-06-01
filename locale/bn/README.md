# Bangla locale (`bn`)

Static Bangla text for debot — edit these JSON files to change phrases without touching Python code.

| File | Purpose |
|------|---------|
| `commands.json` | What the user can say → `action` id |
| `responses.json` | Natural reply **variants** per action (one picked at random) |
| `system.json` | Welcome, errors, listen/thinking prompts |
| `status.json` | Short on-screen status (Bangla) |

## Tips for natural speech

- Write **long, conversational** lines (2–3 sentences) — debot sounds more real.
- Add **3–5 variants** per action in `responses.json`.
- Use conversational words: *আচ্ছা*, *হ্যাঁ*, *চলো*, *বলো তো*, *বুঝেছি*.
- Avoid repeating the same sentence twice in a row (handled in code).
- First time a new line is spoken, edge-tts generates MP3 (needs internet); then it is cached.

After editing, restart debot. TTS cache is per exact sentence in `data/cache/tts/`.
