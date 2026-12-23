# Ultra Ego Vegeta vs Gemini Neon

Antigravity desktop UI themes + MCP Apps plugin (**v21.0.0**) with two independent panels:

## 1. `Pantheon Assistant` *(Clean Chat + Pinned Right-Hand Gimi & Stats)*
Preset: **`The Pantheon — Coding Assistant (Solo Gimi)`** (`pantheon-assistant`).
- **Home:** Cosmic Gimi portrait (`assets/assistant/home-bg.webp`).
- **Active Chat:** Clean dark chat with **Vegeta, Illidan & Sanguinius** fighting synchronized causal anime brawls on the far-left (no screen flashes, no auto-shuffle flicker). **`Chat BG`** and **`Input Gimi`** default to **`Off`** and can be toggled on anytime.
- **Right-Hand Side Pane (`✦ Stats | ⚔ Scenes | ⚙ Settings`):**
  - Opens directly to **`✦ Stats`** with our full-height animated Gimi stage (click to pet, `♡ N`, quick story switcher), live **`Context`** breakdown from local `transcript.jsonl`, **`API-equivalent value`** (`Auto | Gemini | Claude/GPT`), and **`Model Quotas`** (`Weekly` & `5h` via `agy usage --json`).
  - Switching Gimi's story in the right-hand panel never rewrites theme files when `Input Gimi` is `Off`.

## 2. `Vegeta & Gemini`
20-scene pack (`s01–s20`) with 3 presets: `vegeta-ultra-ego`, `vegeta-ultra-ego-companions`, and `vegeta-ultra-ego-combat`.

## Sync on Another Machine
Quit Antigravity (`Cmd+Q`), then run:
```sh
git -C ~/.gemini/config/plugins/vegeta-ultra-ego fetch origin && git -C ~/.gemini/config/plugins/vegeta-ultra-ego reset --hard origin/main
```
Reopen Antigravity. Zero `npm install` or `pip install` needed.
