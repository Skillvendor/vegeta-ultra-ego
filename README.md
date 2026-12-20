# Ultra Ego Vegeta vs Gemini Neon

Antigravity desktop UI theme + Scene Deck MCP App plugin (**v7.0.0**). Keeps Antigravity's built-in Dark mode UI colors untouched (`homeGlow` only) with zero platforms, soft purple/sapphire ambient glows, twinkling stars, and **20 animated HD scenes** starring Purple Ultra Ego Vegeta and Pearl & Sapphire Ultimate Gemini.

## What's New in v7.0.0
- **Left & Right Split Companions:** Vegeta and Gemini flank the left and right edges right above the chat input box, leaving the center open for chat messages (`s11, s12, s13, s14, s16, s17, s18, s19, s20`; `s15 Victory Fist-Bump` stays centered). Toggle **Left & Right / Center** anytime.
- **In-App Scene Deck Panel (`Vegeta & Gemini`):** Open from Antigravity's **side pane `+` menu** or **left sidebar**:
  - **Shuffle Now**, **Prev**, and **Next** buttons
  - **Real true-random timer** (`Off` / `5m` / `15m` / `30m`, default `15m`) that runs in Python and persists across chat switches
  - **Pool filter:** `All 20` / `Companions` / `Combat`
  - **Layout toggle:** `Left & Right` / `Center`
  - **Clickable 20-scene thumbnail picker**

## Presets (Settings > Appearance > Preset)
- **Ultra Ego Vegeta** (`vegeta-ultra-ego`) — Live Scene Deck-driven HD wallpaper (`assets/live-home.svg` + `assets/live-chatcol.svg`), defaulting to `#12 Watching You Type` (Left & Right Split) in Chat and `#18 Hype Squad Cheer` on Home.
- **Ultra Ego Vegeta — Companions HD** (`vegeta-ultra-ego-companions`) — Static fallback 10-scene rotation (`#11–#20`, Left & Right Split in Chat).
- **Ultra Ego Vegeta — Combat HD** (`vegeta-ultra-ego-combat`) — Static fallback 10-scene rotation (`#1–#10`).

## Sync on Another Machine
```sh
git -C ~/.gemini/config/plugins/vegeta-ultra-ego pull
```
Then reload/restart the Antigravity desktop app so the `vegeta-ultra-ego_scenes` MCP server and **Vegeta & Gemini** panel register. No `npm install` or `pip install` needed (pure Python 3 stdlib + pre-bundled single-file HTML UI).
