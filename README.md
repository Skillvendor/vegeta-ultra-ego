# Ultra Ego Vegeta vs Gemini Neon

Antigravity desktop UI themes + MCP Apps plugin (**v19.0.0**) with three independent sidebar/side-pane panels:

## 1. `Gimi Studio` *(Pinned Right-Hand Companion & Stats)*
Preset: **`Gimi Studio — Cosmic Companion`** (`gimi-studio`).
- **Cosmic Gimi wallpaper** on Home & Chat (left half kept dark for legibility; chat background opacity configurable `Off / Subtle / Balanced / Vivid`).
- **Little / Big Gimi Stage:** Switch between cute Chibi Gimi (`moon`, `code`, `boba`, `nap`, `hunt`, `check`) and full-height Solo Gimi poses with interactive petting (`♡ N`), action picker, and auto-reactions to live agent activity.
- **Live Stats Cards:**
  - `Context`: real token usage from local `transcript.jsonl` files, 4-color breakdown bar, cache hit `%`, compactions, and conversation switcher.
  - `API-equivalent value`: `Auto | Gemini | Claude/GPT` estimated spend & cache savings for the selected chat and rolling 7-day cycle.
  - `Model Quotas`: live `Weekly` and `5h` remaining quotas & reset countdowns via `agy usage --json`.

## 2. `Pantheon Assistant`
Preset: **`The Pantheon — Coding Assistant (Solo Gimi)`** (`pantheon-assistant`).
- **Solo Gimi** (17 poses, zero weapons) across **8 unique 16-second 5-act stories** plus optional **`+Anti`** toggle.
- **Vegeta, Illidan & Sanguinius** fight synchronized causal anime brawls in the far-left empty margin.

## 3. `Vegeta & Gemini`
20-scene pack (`s01–s20`) with 3 presets: `vegeta-ultra-ego`, `vegeta-ultra-ego-companions`, and `vegeta-ultra-ego-combat`.

## Sync on Another Machine
```sh
git -C ~/.gemini/config/plugins/vegeta-ultra-ego checkout -- . && git -C ~/.gemini/config/plugins/vegeta-ultra-ego pull
```
Then fully quit and reopen Antigravity (`Cmd+Q`) so all MCP servers (`scenes`, `assistant`, `gimi`) reload. Zero `npm install` or `pip install` needed.
