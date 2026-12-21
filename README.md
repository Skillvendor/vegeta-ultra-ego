# Ultra Ego Vegeta vs Gemini Neon

Antigravity desktop UI themes + Scene Deck MCP Apps plugin (**v18.0.0**). Keeps Antigravity's built-in Dark mode UI colors untouched with zero platforms, soft edge ambient glows, and two independent sidebar panels:

## 1. `Pantheon Assistant`
Preset: **`The Pantheon — Coding Assistant (Solo Gimi)`** (`pantheon-assistant`).
- **Solo Gimi** (17 poses, zero weapons) sits around the prompt bar with **8 unique 16-second 5-act stories** (`coder_life`, `roam_tour`, `chibi_squad`, `boba_juggle`, `ribbon_referee`, `ribbon_patrol`, `night_cozy`, `ship_party`), plus an optional **`+Anti`** toggle.
- **Vegeta, Illidan & Sanguinius** fight synchronized causal anime brawls in the far-left empty margin.
- **Controls:** `Shuffle Now`, `Prev / Next`, `Pool`, `Fight` (`Chill` / `Lively` / `Chaos`), `Gimi` (`Auto (8)` / all 8 stories / `+Anti`), `Clarity` (`Subtle` / `Balanced` / `Vivid`), `Size` (`Micro` / `Tiny` / `Small` / `Medium`), `Quotes` (`On` / `Off`), and `Timer` (`Off` / `5m` / `15m` / `30m`).

## 2. `Vegeta & Gemini`
20-scene pack (`s01–s20`) with 3 presets:
- **Ultra Ego Vegeta** (`vegeta-ultra-ego`) — live Scene Deck-driven wallpaper.
- **Ultra Ego Vegeta — Companions HD** (`vegeta-ultra-ego-companions`) — static 10-scene Left & Right Split fallback.
- **Ultra Ego Vegeta — Combat HD** (`vegeta-ultra-ego-combat`) — static 10-scene combat fallback.

## Sync on Another Machine
```sh
git -C ~/.gemini/config/plugins/vegeta-ultra-ego checkout -- . && git -C ~/.gemini/config/plugins/vegeta-ultra-ego pull
```
Then fully quit and reopen Antigravity so both MCP servers (`scenes` & `assistant`) reload. Zero `npm install` or `pip install` needed.
