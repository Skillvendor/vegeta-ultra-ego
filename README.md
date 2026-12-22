# Ultra Ego Vegeta vs Gemini Neon

Antigravity desktop UI themes + MCP Apps plugin (**v20.0.0**) with two independent panels:

## 1. `Pantheon Assistant` *(Unified Wallpaper + Pinned Right-Hand Stats & Gimi)*
Preset: **`The Pantheon — Coding Assistant (Solo Gimi)`** (`pantheon-assistant`).
- **Home:** Cosmic Gimi portrait (`assets/assistant/home-bg.webp`).
- **Chat:** Left-dimmed cosmic Gimi backdrop (`Off / Subtle / Balanced / Vivid`) **+** Vegeta, Illidan & Sanguinius fighting synchronized causal anime brawls in the far-left empty margin.
- **Chat Column:** Full-height Solo Gimi (17 poses, zero weapons, zero chibis) across **8 unique 16-second 5-act stories**, toggleable between **`Right`** and **`Left`** (plus optional **`+Anti`** toggle).
- **Right-Hand Side Pane (`✦ Stats | ⚔ Scenes | ⚙ Settings`):**
  - Opens directly to **`✦ Stats`** with our full-height animated Gimi stage (click to pet, `♡ N`, quick story switcher), live **`Context`** breakdown from local `transcript.jsonl`, **`API-equivalent value`** (`Auto | Gemini | Claude/GPT` chat & 7d cycle), and **`Model Quotas`** (`Weekly` & `5h` via `agy usage --json`).
  - **`⚔ Scenes`** tab gives full scene picker (`a01–a08`), `Shuffle Now`, `Fight`, `Gimi` story selector, `Gimi Side` (`Right | Left`), `Chat BG`, `Clarity`, `Size`, `Quotes`, and `Timer`.

## 2. `Vegeta & Gemini`
20-scene pack (`s01–s20`) with 3 presets: `vegeta-ultra-ego`, `vegeta-ultra-ego-companions`, and `vegeta-ultra-ego-combat`.

## Sync on Another Machine
```sh
git -C ~/.gemini/config/plugins/vegeta-ultra-ego checkout -- . && git -C ~/.gemini/config/plugins/vegeta-ultra-ego pull
```
Then fully quit and reopen Antigravity (`Cmd+Q`) so both MCP servers (`scenes`, `assistant`) reload. Zero `npm install` or `pip install` needed.
