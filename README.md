# Ultra Ego Vegeta vs Gemini Neon

Antigravity desktop UI themes + MCP Apps + native UI Sidecar plugin (**v22.0.0**) with two independent panels:

## 1. `Pantheon Assistant` *(Local & Remote Right-Hand Sidecar)*
Preset: **`The Pantheon — Coding Assistant (Solo Gimi)`** (`pantheon-assistant`).
- **Home:** Cosmic Gimi portrait (`assets/assistant/home-bg.webp`).
- **Active Chat:** Clean dark chat with **Vegeta, Illidan & Sanguinius** fighting synchronized causal anime brawls on the far-left. **`Chat BG`** and **`Input Gimi`** default to **`Off`**.
- **Right-Hand UI Sidecar (`sidecars/assistant_panel/`, works on local & remote chats):**
  - Opens directly to **`✦ Stats`** with our full-height animated Gimi stage (click to pet, `♡ N`, quick story switcher), live **`Context`** breakdown for the active chat (`window.sidecar.conversationId`), **`API-equivalent value`** (`Auto | Gemini | Claude/GPT`), and **`Model Quotas`** (`Weekly` & `5h` via `agy usage --json`).
  - **`⚔ Scenes`** tab controls scenes (`a01–a08`), `Fight`, `Gimi`, `Input Gimi` (`Off | Left | Right`), `Chat BG`, `Clarity`, `Size`, `Quotes`, and `Timer`.

## 2. `Vegeta & Gemini`
20-scene pack (`s01–s20`) with 3 presets: `vegeta-ultra-ego`, `vegeta-ultra-ego-companions`, and `vegeta-ultra-ego-combat`.

## Sync on Another Machine
Quit Antigravity (`Cmd+Q`), then run:
```sh
git -C ~/.gemini/config/plugins/vegeta-ultra-ego fetch origin && git -C ~/.gemini/config/plugins/vegeta-ultra-ego reset --hard origin/main
```
Reopen Antigravity and make sure the plugin is enabled under **Customizations / Plugins**. Zero `npm install` or `pip install` needed.
