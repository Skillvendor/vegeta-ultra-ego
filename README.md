# Ultra Ego Vegeta vs Gemini Neon

Antigravity desktop UI themes + Scene Deck MCP Apps plugin (**v8.0.0**). Keeps Antigravity's built-in Dark mode UI colors untouched with zero platforms, soft edge ambient glows, and two completely independent sidebar panels:

## 1. `Trinity Scenes` *(NEW in v8.0.0)*
Separate sidebar / side-pane `+` panel and preset (**`The Trinity — Sanguinius, Vegeta & Gimi`**) featuring **12 pure Japanese anime scenes** (`t01–t12`):
- **Sanguinius** (`#1 + #4` burnished bronze-gold Primarch armor & `#2` Fierce Battle-Angel with Blade Encarmine for action poses)
- **Ultra Ego Vegeta**
- **`#3` Gimi & `#7` Anti** (cosmic midnight-sapphire & obsidian-gold twin sisters)
- **Animated `BG-1 + BG-5` Dark Backdrop:** pitch-dark readable center with soft gold/crimson, purple & sapphire corner glows, drifting golden feathers on the left, and glowing cyan silk mist + stars on the right.
- **Controls:** `Shuffle Now`, `Prev / Next`, `Pool` (`All 12` / `Cozy` / `Action`), `Layout` (`Left & Right` / `Center`), `Size` (`Tiny` / `Small` / `Medium`), `Timer` (`Off` / `5m` / `15m` / `30m`), and clickable 12-scene picker (`8` clean split scenes `t01–t08` + `4` full centered action/council squads `t09–t12`).

## 2. `Vegeta & Gemini` *(Untouched)*
Original 20-scene pack (`s01–s20`) with its own 3 presets:
- **Ultra Ego Vegeta** (`vegeta-ultra-ego`) — live Scene Deck-driven wallpaper.
- **Ultra Ego Vegeta — Companions HD** (`vegeta-ultra-ego-companions`) — static 10-scene Left & Right Split fallback.
- **Ultra Ego Vegeta — Combat HD** (`vegeta-ultra-ego-combat`) — static 10-scene combat fallback.

## Sync on Another Machine
```sh
git -C ~/.gemini/config/plugins/vegeta-ultra-ego checkout -- assets/live-chatcol.svg assets/live-home.svg themes/vegeta-ultra-ego.json && git -C ~/.gemini/config/plugins/vegeta-ultra-ego pull
```
Then restart/reload the Antigravity desktop app so both MCP servers (`scenes` & `trinity`) and the **`Trinity Scenes`** sidebar entry register. Zero `npm install` or `pip install` needed.
