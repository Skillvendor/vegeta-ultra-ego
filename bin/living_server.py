#!/usr/bin/env python3
import argparse
import base64
import json
import os
import random
import sys
import threading
import time
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape as xml_escape
from live25d_fx import LIVE25D_CSS, LIVE25D_DEFS, build_cross_spells_svg, build_live25d_scene_body

APP_URI = "ui://living-pantheon/deck.html"
DEFAULT_PROTOCOL = "2024-11-05"

LIVING_DEFS = (
    "<defs>"
    '<radialGradient id="auraLivingL" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#f59e0b" stop-opacity="0.17"/>'
    '<stop offset="48%" stop-color="#10b981" stop-opacity="0.11"/>'
    '<stop offset="82%" stop-color="#9333ea" stop-opacity="0.06"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="auraSapph" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0.16"/>'
    '<stop offset="55%" stop-color="#7c3aed" stop-opacity="0.08"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="auraFel" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#34d399" stop-opacity="0.16"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="eLiving" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#f59e0b" stop-opacity="0"/>'
    '<stop offset="45%" stop-color="#10b981" stop-opacity="0.18"/>'
    '<stop offset="78%" stop-color="#a855f7" stop-opacity="0.16"/>'
    '<stop offset="100%" stop-color="#9333ea" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="eSapph" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0"/>'
    '<stop offset="68%" stop-color="#7dd3fc" stop-opacity="0.16"/>'
    '<stop offset="100%" stop-color="#a855f7" stop-opacity="0"/></linearGradient>'
    '<g id="st"><path d="M0-9C1-2 2-1 9 0C2 1 1 2 0 9C-1 2-2 1-9 0C-2-1-1-2 0-9Z"/></g>'
    '<g id="fe"><path d="M0-10C3-6 4-1 1 8L0 11C-1 6-3 1-2-5C-1-8 0-10 0-10Z" fill="#fde68a" fill-opacity="0.72"/></g>'
    + LIVE25D_DEFS +
    "</defs>"
)

LIVING_CSS = (
    ".m-float{animation:mFloat 3.6s ease-in-out infinite}"
    ".m-breath{animation:mBreath 3.2s ease-in-out infinite}"
    ".m-cozy{animation:mCozy 4s ease-in-out infinite}"
    ".m-bounce{animation:mBounce 2s ease-in-out infinite}"
    ".m-dash{animation:mDash 2.2s ease-in-out infinite}"
    ".alt-delay{animation-delay:-1.3s}"
    ".fx-p{animation:fxP 2.2s ease-in-out infinite}"
    ".fx-p2{animation:fxP 1.7s ease-in-out -.6s infinite}"
    ".fx-rise{animation:fxRise 3.2s ease-out infinite}"
    ".fx-rise2{animation:fxRise 3.2s ease-out -1.4s infinite}"
    ".fx-fall{animation:fxFall 3.8s ease-in-out infinite}"
    ".fx-fall2{animation:fxFall 4.4s ease-in-out -1.8s infinite}"
    ".fx-ring{animation:fxRing 2.1s ease-out infinite}"
    ".fx-zap{animation:fxZap 1.1s steps(2,end) infinite}"
    ".fx-tw{animation:fxTw 3.6s ease-in-out infinite}"
    ".fx-tw2{animation:fxTw 4.5s ease-in-out -1.3s infinite}"
    ".fx-tw3{animation:fxTw 3.1s ease-in-out -2.1s infinite}"
    ".q-l{animation:qFloat 5.2s ease-in-out infinite}"
    ".q-r{animation:qFloat 5.2s ease-in-out -2.6s infinite}"
    ".q-c{animation:qFloat 5.2s ease-in-out infinite}"
    "@keyframes mFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}"
    "@keyframes mBreath{0%,100%{transform:scaleY(1) translateY(0)}50%{transform:scaleY(1.016) translateY(-1.5px)}}"
    "@keyframes mCozy{0%,100%{transform:rotate(-.6deg) translateY(0)}50%{transform:rotate(.6deg) translateY(-2px)}}"
    "@keyframes mBounce{0%,100%{transform:translateY(0)}45%{transform:translateY(-5px)}60%{transform:translateY(0)}80%{transform:translateY(-2px)}}"
    "@keyframes mDash{0%,100%{transform:translateX(-1.5px)}50%{transform:translateX(2px) translateY(-2px)}}"
    "@keyframes fxP{0%,100%{opacity:.28;transform:scale(.92)}50%{opacity:.95;transform:scale(1.12)}}"
    "@keyframes fxRise{0%{opacity:0;transform:translateY(5px) scale(.85)}30%{opacity:.85}100%{opacity:0;transform:translateY(-22px) scale(1.08)}}"
    "@keyframes fxFall{0%{opacity:0;transform:translateY(-14px) rotate(-14deg)}22%{opacity:.85}100%{opacity:0;transform:translateY(32px) rotate(18deg)}}"
    "@keyframes fxRing{0%{opacity:.78;transform:scale(.45)}100%{opacity:0;transform:scale(1.55)}}"
    "@keyframes fxZap{0%,45%,100%{opacity:.2}50%,85%{opacity:1}}"
    "@keyframes fxTw{0%,100%{opacity:.18}50%{opacity:.78}}"
    "@keyframes qFloat{0%,100%{opacity:.8;transform:translateY(0)}50%{opacity:.97;transform:translateY(-2.5px)}}"
    "@media(prefers-reduced-motion:reduce){"
    ".m-float,.m-breath,.m-cozy,.m-bounce,.m-dash,"
    ".fx-p,.fx-p2,.fx-rise,.fx-rise2,.fx-fall,.fx-fall2,.fx-ring,.fx-zap,"
    ".fx-tw,.fx-tw2,.fx-tw3,.q-l,.q-r,.q-c{animation:none}}"
    + LIVE25D_CSS
)

SIZE_PRESETS = {
    "micro": {
        "split_w_l": 72.0, "split_w_r": 58.0, "split_h": 60.0, "lx": 54, "rx": 814,
        "split_fx": 0.32, "aura_rx": 54, "aura_ry": 36,
        "center_box": 104.0, "center_fx": 0.38,
    },
    "tiny": {
        "split_w_l": 88.0, "split_w_r": 72.0, "split_h": 74.0, "lx": 64, "rx": 806,
        "split_fx": 0.38, "aura_rx": 66, "aura_ry": 44,
        "center_box": 122.0, "center_fx": 0.44,
    },
    "small": {
        "split_w_l": 112.0, "split_w_r": 92.0, "split_h": 94.0, "lx": 78, "rx": 794,
        "split_fx": 0.48, "aura_rx": 82, "aura_ry": 54,
        "center_box": 144.0, "center_fx": 0.52,
    },
    "medium": {
        "split_w_l": 146.0, "split_w_r": 120.0, "split_h": 124.0, "lx": 98, "rx": 776,
        "split_fx": 0.60, "aura_rx": 104, "aura_ry": 68,
        "center_box": 178.0, "center_fx": 0.64,
    },
}

LIVING_QUOTES = {
    "l01": (("Best seat above the prompt.", "#c084fc"), ("Boba check—ready to ship!", "#7dd3fc")),
    "l02": (("Ramen, chalice, fel-tea. Set.", "#fbbf24"), ("Iced coffee from upside-down!", "#a78bfa")),
    "l03": (("I see every flaw in that diff.", "#34d399"), ("Oooh, clever refactor!", "#7dd3fc")),
    "l04": (("Bug spotted. Attack from above!", "#34d399"), ("Deploying zero-G intercept!", "#a78bfa")),
    "l05": (("Strategy table shows one red.", "#fbbf24"), ("Dropping hotfix via portal!", "#7dd3fc")),
    "l06": (("Even legends need a campfire.", "#fbbf24"), ("Cozy night on twin crescents.", "#a78bfa")),
    "l07": (("Aligning the fel rune modules.", "#34d399"), ("Juggling commit cubes!", "#fde68a")),
    "l08": (("Green check! To the Pantheon!", "#34d399"), ("Cheers to zero regressions!", "#7dd3fc")),
    "l09": (("Patrolling the prompt perimeter!", "#34d399"), ("Gliding smooth on zero-G!", "#7dd3fc")),
    "l10": (("Get back here, red bug!", "#c084fc"), ("Hehe, watch them chase it!", "#7dd3fc")),
    "l11": (("Catch this Hakai bolt!", "#c084fc"), ("Zero-G shield—deflected!", "#a78bfa")),
    "l12": (("Quiet vigil across the canvas.", "#fbbf24"), ("Drifting softly behind chat.", "#7dd3fc")),
}


def render_quote_pill(text, accent, anchor_x, top_y, side):
    safe = xml_escape(text)
    pw = max(96, min(214, int(len(text) * 5.05) + 22))
    ph = 20
    if side == "left":
        px = 12.0
        cls = "q-l"
    elif side == "right":
        px = round(852.0 - pw, 1)
        cls = "q-r"
    else:
        px = round(432.0 - pw / 2.0, 1)
        cls = "q-c"
    py = round(max(12.0, top_y - ph - 9), 1)
    tx = round(max(px + 14.0, min(px + pw - 14.0, float(anchor_x))), 1)
    cx = round(px + pw / 2.0, 1)
    ty = round(py + 13.2, 1)
    pts = f"{tx - 4},{py + ph - 0.5} {tx + 4},{py + ph - 0.5} {tx},{py + ph + 4.5}"
    return (
        f'<g class="{cls}">'
        f'<polygon points="{pts}" fill="#0c0e15" fill-opacity="0.88" stroke="{accent}" stroke-opacity="0.62" stroke-width="0.8"/>'
        f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="#0c0e15" fill-opacity="0.88" stroke="{accent}" stroke-opacity="0.65" stroke-width="0.9"/>'
        f'<text x="{cx}" y="{ty}" text-anchor="middle" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="8.5" font-weight="600" fill="#f4f4f5">{safe}</text>'
        "</g>"
    )


def living_split_fx(sid):
    lfx = (
        '<g transform="translate(-34,-186)"><g class="fx-fall"><use href="#fe"/></g></g>'
        '<g transform="translate(26,-162)"><g class="fx-p"><use href="#st" fill="#34d399" transform="scale(.52)"/></g></g>'
    )
    rfx = '<g transform="translate(34,-176)"><g class="fx-p2"><use href="#st" fill="#7dd3fc" transform="scale(.52)"/></g></g>'
    if sid == "l04":
        lfx = (
            '<g transform="translate(-30,-182)"><g class="fx-zap"><use href="#st" fill="#fb923c" transform="scale(.64)"/></g></g>'
            '<g transform="translate(30,-190)"><g class="fx-zap"><use href="#st" fill="#34d399" transform="scale(.64)"/></g></g>'
        )
        rfx = '<g transform="translate(32,-160)"><g class="fx-ring"><circle r="18" fill="none" stroke="#7dd3fc" stroke-width="1.8"/></g></g>'
    elif sid == "l05":
        lfx = '<g transform="translate(0,-116)"><g class="fx-p"><use href="#st" fill="#38bdf8" transform="scale(.54)"/></g></g>'
        rfx = '<g transform="translate(32,-176)"><g class="fx-p2"><use href="#st" fill="#fde68a" transform="scale(.5)"/></g></g>'
    elif sid == "l06":
        lfx = '<g transform="translate(4,-108)"><g class="fx-rise"><use href="#st" fill="#fbbf24" transform="scale(.56)"/></g></g>'
        rfx = '<g transform="translate(34,-168)"><g class="fx-p2"><use href="#st" fill="#7dd3fc" transform="scale(.5)"/></g></g>'
    elif sid == "l07":
        lfx = '<g transform="translate(36,-152)"><g class="fx-rise"><use href="#st" fill="#34d399" transform="scale(.6)"/></g></g>'
        rfx = '<g transform="translate(34,-168)"><g class="fx-rise2"><use href="#st" fill="#fde68a" transform="scale(.52)"/></g></g>'
    elif sid == "l08":
        lfx = '<g transform="translate(-30,-186)"><g class="fx-fall"><use href="#st" fill="#fde047" transform="scale(.56)"/></g></g>'
        rfx = '<g transform="translate(32,-186)"><g class="fx-fall2"><use href="#st" fill="#7dd3fc" transform="scale(.58)"/></g></g>'
    return lfx, rfx


def living_center_fx(sid):
    if sid == "l04":
        return (
            '<g transform="translate(-74,-186)"><g class="fx-zap"><use href="#st" fill="#fb923c" transform="scale(.7)"/></g></g>'
            '<g transform="translate(72,-182)"><g class="fx-ring"><circle r="18" fill="none" stroke="#7dd3fc" stroke-width="1.8"/></g></g>'
        )
    return (
        '<g transform="translate(-62,-180)"><g class="fx-fall"><use href="#fe"/></g></g>'
        '<g transform="translate(64,-182)"><g class="fx-p2"><use href="#st" fill="#34d399" transform="scale(.6)"/></g></g>'
    )


class LivingDeckServer:
    def __init__(self, plugin_root, data_dir, static_default=False):
        self.plugin_root = os.path.abspath(plugin_root)
        self.pack_assets = os.path.join(self.plugin_root, "assets", "living")
        self.live_dir = os.path.join(self.pack_assets, "live")
        self.scenes_dir = os.path.join(self.pack_assets, "scenes")
        self.thumbs_dir = os.path.join(self.scenes_dir, "thumbs")
        self.sprites_dir = os.path.join(self.pack_assets, "sprites")
        self.data_dir = os.path.abspath(data_dir)
        self.state_path = os.path.join(self.data_dir, "living_state.json")
        self.html_path = os.path.join(self.plugin_root, "app", "living-deck.html")
        self.theme_path = os.path.join(self.plugin_root, "themes", "pantheon-living.json")
        self.lock = threading.RLock()

        with open(os.path.join(self.scenes_dir, "scenes.json"), "r", encoding="utf-8") as f:
            self.scenes = json.load(f)
        self.scenes_by_id = {s["id"]: s for s in self.scenes}

        self.sprites_meta = {}
        self.sprites_b64 = {}
        sp_meta_path = os.path.join(self.sprites_dir, "sprites.json")
        if os.path.exists(sp_meta_path):
            with open(sp_meta_path, "r", encoding="utf-8") as f:
                self.sprites_meta = json.load(f)
            for sname in self.sprites_meta:
                with open(os.path.join(self.sprites_dir, f"{sname}.webp"), "rb") as f:
                    self.sprites_b64[sname] = base64.b64encode(f.read()).decode("ascii")

        self.thumb_b64 = {}
        for s in self.scenes:
            tp = os.path.join(self.thumbs_dir, f"{s['id']}.webp")
            with open(tp, "rb") as f:
                self.thumb_b64[s["id"]] = base64.b64encode(f.read()).decode("ascii")

        os.makedirs(self.data_dir, exist_ok=True)
        self.state = self._load_state()
        self.render_live_svgs(static_default=static_default)

    def _default_state(self):
        return {
            "chatScene": "l09",
            "homeScene": "l05",
            "filter": "all",
            "layout": "split",
            "size": "small",
            "motion": "active",
            "quotes": True,
            "intervalMinutes": 15,
            "lastShuffleTs": time.time(),
            "rev": 0,
        }

    def _load_state(self):
        st = self._default_state()
        if os.path.exists(self.state_path):
            try:
                with open(self.state_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    st.update(loaded)
            except Exception as exc:
                sys.stderr.write(f"Failed to load living_state.json: {exc}\n")
        if st.get("chatScene") not in self.scenes_by_id:
            st["chatScene"] = "l09"
        if st.get("homeScene") not in self.scenes_by_id:
            st["homeScene"] = "l05"
        if st.get("filter") not in ("all", "live25d", "perchers", "dioramas"):
            st["filter"] = "all"
        if st.get("layout") not in ("split", "center"):
            st["layout"] = "split"
        if st.get("size") not in SIZE_PRESETS:
            st["size"] = "small"
        if st.get("motion") not in ("calm", "active", "clash"):
            st["motion"] = "active"
        st["quotes"] = bool(st.get("quotes", True))
        try:
            st["intervalMinutes"] = int(st.get("intervalMinutes", 15))
        except Exception:
            st["intervalMinutes"] = 15
        if st["intervalMinutes"] not in (0, 5, 15, 30):
            st["intervalMinutes"] = 15
        if not isinstance(st.get("lastShuffleTs"), (int, float)):
            st["lastShuffleTs"] = time.time()
        try:
            st["rev"] = max(0, int(st.get("rev", 0)))
        except Exception:
            st["rev"] = 0
        return st

    def _save_state(self):
        tmp = self.state_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)
        os.replace(tmp, self.state_path)

    def _pool(self):
        flt = self.state["filter"]
        if flt in ("live25d", "perchers", "dioramas"):
            return [s["id"] for s in self.scenes if s["category"] == flt]
        return [s["id"] for s in self.scenes]

    def _read_b64(self, filename):
        with open(os.path.join(self.scenes_dir, filename), "rb") as f:
            return base64.b64encode(f.read()).decode("ascii")

    def _atomic_write_svg(self, rel_name, svg_text):
        data = svg_text.encode("utf-8")
        if len(data) > 524288:
            raise ValueError(f"{rel_name} exceeded 512 KiB ({len(data)} bytes)")
        ET.fromstring(data)
        target = os.path.join(self.pack_assets, rel_name)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        tmp = target + ".tmp"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, target)

    def _atomic_write_theme_json(self, home_src, chatcol_src):
        theme_obj = {
            "id": "pantheon-living",
            "label": "The Pantheon — Living World (A & B)",
            "mode": "dark",
            "seeds": {
                "homeGlow": "#f59e0b26",
            },
            "wallpapers": {
                "home": {
                    "src": home_src,
                    "rendering": "auto",
                    "opacity": 1,
                },
                "chat": {
                    "src": "assets/living/chat-backdrop.svg",
                    "rendering": "auto",
                    "opacity": 1,
                },
                "chatColumn": {
                    "src": chatcol_src,
                    "rendering": "auto",
                    "opacity": 0.68,
                },
            },
        }
        os.makedirs(os.path.dirname(self.theme_path), exist_ok=True)
        tmp = self.theme_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(theme_obj, f, indent=2)
            f.write("\n")
        os.replace(tmp, self.theme_path)

    def _prune_live_svgs(self):
        if not os.path.isdir(self.live_dir):
            return
        for prefix in ("chatcol-", "home-"):
            entries = []
            for name in os.listdir(self.live_dir):
                if name.startswith(prefix) and name.endswith(".svg"):
                    rev_str = name[len(prefix) : -4]
                    if rev_str.isdigit():
                        entries.append((int(rev_str), os.path.join(self.live_dir, name)))
            entries.sort(key=lambda item: item[0], reverse=True)
            for _, path in entries[2:]:
                try:
                    os.remove(path)
                except Exception as exc:
                    sys.stderr.write(f"Could not prune {path}: {exc}\n")

    def build_chatcol_svg(self, sid, layout, size="small", quotes=True, motion="active"):
        meta = self.scenes_by_id[sid]
        cfg = SIZE_PRESETS.get(size, SIZE_PRESETS["small"])
        base_cy = 684
        q_svg = ""
        qpair = LIVING_QUOTES.get(sid)

        if meta.get("mode") and self.sprites_b64 and layout == "split":
            body = build_live25d_scene_body(
                meta["mode"], size, motion, self.sprites_b64, self.sprites_meta, qpair, quotes, render_quote_pill
            )
        elif layout == "split" and meta["splitable"]:
            lb = self._read_b64(f"{sid}_L.webp")
            rb = self._read_b64(f"{sid}_R.webp")
            lw, lh = meta["leftSize"]
            rw, rh = meta["rightSize"]
            max_h = cfg["split_h"] * (1.42 if meta.get("tall") else 1.0)
            sl = min(cfg["split_w_l"] / max(lw, 1), max_h / max(lh, 1))
            sr = min(cfg["split_w_r"] / max(rw, 1), max_h / max(rh, 1))
            dlw, dlh = round(lw * sl, 1), round(lh * sl, 1)
            drw, drh = round(rw * sr, 1), round(rh * sr, 1)
            lx, rx = cfg["lx"], cfg["rx"]
            arx, ary = cfg["aura_rx"], round(cfg["aura_ry"] * (1.28 if meta.get("tall") else 1.0), 1)
            fxs = cfg["split_fx"]
            aura_cy = round(base_cy - max(dlh, drh) * 0.45, 1)
            lfx, rfx = living_split_fx(sid)
            m_class = "d25-l" if motion != "calm" else meta["motion"]
            m_class_r = "d25-r" if motion != "calm" else f'{meta["motion"]} alt-delay'
            spell_fx = build_cross_spells_svg(motion, intense=(sid in ("l04", "l08"))) if (motion == "clash" or (motion == "active" and sid in ("l04", "l05", "l07", "l08"))) else ""
            if quotes and qpair:
                lq, rq = qpair
                if lq:
                    q_svg += render_quote_pill(lq[0], lq[1], lx, base_cy - dlh, "left")
                if rq:
                    q_svg += render_quote_pill(rq[0], rq[1], rx, base_cy - drh, "right")
            body = (
                f'<ellipse cx="{lx}" cy="{aura_cy}" rx="{arx}" ry="{ary}" fill="url(#auraLivingL)"/>'
                f'<ellipse cx="{rx}" cy="{aura_cy}" rx="{round(arx * 0.88, 1)}" ry="{ary}" fill="url(#auraSapph)"/>'
                f'<g transform="translate({lx},{base_cy})">'
                f'<g class="{m_class}"><image x="{round(-dlw/2,1)}" y="{round(-dlh,1)}" width="{dlw}" height="{dlh}" href="data:image/webp;base64,{lb}"/></g>'
                f'<g transform="scale({fxs})">{lfx}</g></g>'
                f'<g transform="translate({rx},{base_cy})">'
                f'<g class="{m_class_r}"><image x="{round(-drw/2,1)}" y="{round(-drh,1)}" width="{drw}" height="{drh}" href="data:image/webp;base64,{rb}"/></g>'
                f'<g transform="scale({fxs})">{rfx}</g></g>'
                f"{spell_fx}{q_svg}"
            )
        else:
            cb = self._read_b64(f"{sid}.webp")
            cbox = cfg["center_box"]
            half = round(cbox / 2.0, 1)
            pad_bottom = (511 - meta["y2"]) / 512.0 * cbox
            scene_cy = round(base_cy + pad_bottom, 1)
            fxs = cfg["center_fx"]
            aura_rx = round(cbox * 0.85, 1)
            aura_ry = round(cbox * 0.48, 1)
            aura_cy = round(base_cy - cbox * 0.42, 1)
            if quotes and qpair and qpair[0]:
                q_svg = render_quote_pill(qpair[0][0], qpair[0][1], 432, base_cy - cbox * 0.88, "center")
            body = (
                f'<ellipse cx="432" cy="{aura_cy}" rx="{aura_rx}" ry="{aura_ry}" fill="url(#auraLivingL)"/>'
                f'<ellipse cx="432" cy="{aura_cy}" rx="{aura_rx}" ry="{aura_ry}" fill="url(#auraSapph)"/>'
                f'<g transform="translate(432,{scene_cy})">'
                f'<g class="{meta["motion"]}"><image x="{-half}" y="{-cbox}" width="{cbox}" height="{cbox}" preserveAspectRatio="xMidYMax meet" href="data:image/webp;base64,{cb}"/></g>'
                f'<g transform="scale({fxs})">{living_center_fx(sid)}</g></g>'
                f"{q_svg}"
            )

        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"{LIVING_DEFS}<style>{LIVING_CSS}</style>"
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 864 800" preserveAspectRatio="xMidYMax meet">'
            '<rect x="1.5" y="0" width="1.2" height="800" fill="url(#eLiving)"/>'
            '<rect x="861.3" y="0" width="1.2" height="800" fill="url(#eSapph)"/>'
            f"{body}</svg></svg>"
        )

    def build_home_svg(self, sid):
        meta = self.scenes_by_id[sid]
        hb = self._read_b64(f"{sid}.webp")
        star_pts = [
            (92, 46, "fx-tw", 0.34, "#fde68a"), (218, 38, "fx-tw2", 0.25, "#6ee7b7"),
            (366, 60, "fx-tw3", 0.32, "#d8b4fe"), (736, 52, "fx-tw", 0.32, "#7dd3fc"),
            (886, 40, "fx-tw2", 0.26, "#fde68a"), (1008, 56, "fx-tw3", 0.34, "#bae6fd"),
        ]
        stars = "".join(
            f'<g transform="translate({sx},{sy})"><use class="{cl}" href="#st" fill="{col}" transform="scale({sc})"/></g>'
            for sx, sy, cl, sc, col in star_pts
        )
        feathers = (
            '<g transform="translate(178,108)"><g class="fx-fall"><use href="#fe"/></g></g>'
            '<g transform="translate(920,122)"><g class="fx-fall2"><use href="#fe"/></g></g>'
        )
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"{LIVING_DEFS}<style>{LIVING_CSS}</style>"
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1100 620" preserveAspectRatio="xMidYMin meet">'
            '<ellipse cx="260" cy="145" rx="280" ry="150" fill="url(#auraLivingL)"/>'
            '<ellipse cx="550" cy="175" rx="240" ry="140" fill="url(#auraFel)"/>'
            '<ellipse cx="840" cy="145" rx="280" ry="150" fill="url(#auraSapph)"/>'
            f"{stars}{feathers}"
            '<g transform="translate(550,276)">'
            f'<g class="{meta["motion"]}"><image x="-112" y="-224" width="224" height="224" preserveAspectRatio="xMidYMax meet" href="data:image/webp;base64,{hb}"/></g>'
            f'<g transform="scale(0.84)">{living_center_fx(sid)}</g></g></svg></svg>'
        )

    def render_live_svgs(self, static_default=False):
        with self.lock:
            chat_svg = self.build_chatcol_svg(
                self.state["chatScene"],
                self.state["layout"],
                self.state["size"],
                self.state["quotes"],
                self.state["motion"],
            )
            home_svg = self.build_home_svg(self.state["homeScene"])
            if static_default:
                self._atomic_write_svg("live-chatcol.svg", chat_svg)
                self._atomic_write_svg("live-home.svg", home_svg)
                self._atomic_write_theme_json("assets/living/live-home.svg", "assets/living/live-chatcol.svg")
            else:
                rev = max(0, int(self.state.get("rev", 0))) + 1
                self.state["rev"] = rev
                self._save_state()
                os.makedirs(self.live_dir, exist_ok=True)
                chat_rel = f"live/chatcol-{rev}.svg"
                home_rel = f"live/home-{rev}.svg"
                self._atomic_write_svg(chat_rel, chat_svg)
                self._atomic_write_svg(home_rel, home_svg)
                self._atomic_write_theme_json(f"assets/living/{home_rel}", f"assets/living/{chat_rel}")
                self._prune_live_svgs()

    def state_payload(self):
        with self.lock:
            scenes_out = [
                {
                    "id": s["id"],
                    "num": s["num"],
                    "title": s["title"],
                    "category": s["category"],
                    "tall": bool(s.get("tall")),
                    "splitable": s["splitable"],
                    "thumb": self.thumb_b64[s["id"]],
                }
                for s in self.scenes
            ]
            return {
                "chatScene": self.state["chatScene"],
                "homeScene": self.state["homeScene"],
                "filter": self.state["filter"],
                "layout": self.state["layout"],
                "size": self.state["size"],
                "motion": self.state["motion"],
                "quotes": self.state["quotes"],
                "intervalMinutes": self.state["intervalMinutes"],
                "lastShuffleTs": self.state["lastShuffleTs"],
                "serverNowTs": time.time(),
                "scenes": scenes_out,
            }

    def shuffle_now(self):
        with self.lock:
            pool = self._pool()
            cur = self.state["chatScene"]
            choices = [sid for sid in pool if sid != cur] or pool
            new_chat = random.choice(choices)
            home_choices = [sid for sid in pool if sid != new_chat] or pool
            new_home = random.choice(home_choices)
            self.state["chatScene"] = new_chat
            self.state["homeScene"] = new_home
            self.state["lastShuffleTs"] = time.time()
            self._save_state()
            self.render_live_svgs()
            return new_chat, new_home

    def set_scene(self, scene_id=None, direction=None):
        with self.lock:
            pool = self._pool()
            cur = self.state["chatScene"]
            if direction in ("prev", "next"):
                idx = pool.index(cur) if cur in pool else 0
                step = 1 if direction == "next" else -1
                target = pool[(idx + step) % len(pool)]
            elif scene_id and scene_id in self.scenes_by_id:
                target = scene_id
            else:
                target = cur
            self.state["chatScene"] = target
            self.state["lastShuffleTs"] = time.time()
            self._save_state()
            self.render_live_svgs()
            return target

    def set_config(self, filter_val=None, layout=None, size=None, motion=None, quotes=None, interval_minutes=None):
        with self.lock:
            if filter_val in ("all", "live25d", "perchers", "dioramas"):
                self.state["filter"] = filter_val
                pool = self._pool()
                if self.state["chatScene"] not in pool:
                    self.state["chatScene"] = pool[0]
                if self.state["homeScene"] not in pool:
                    self.state["homeScene"] = pool[1 % len(pool)]
            if layout in ("split", "center"):
                self.state["layout"] = layout
            if size in SIZE_PRESETS:
                self.state["size"] = size
            if motion in ("calm", "active", "clash"):
                self.state["motion"] = motion
            if quotes is not None:
                self.state["quotes"] = bool(quotes)
            if interval_minutes is not None:
                try:
                    iv = int(interval_minutes)
                    if iv in (0, 5, 15, 30):
                        self.state["intervalMinutes"] = iv
                        self.state["lastShuffleTs"] = time.time()
                except Exception:
                    pass
            self._save_state()
            self.render_live_svgs()

    def start_timer_thread(self):
        def loop():
            while True:
                time.sleep(5)
                try:
                    with self.lock:
                        iv = self.state["intervalMinutes"]
                        due = iv > 0 and (time.time() - self.state["lastShuffleTs"] >= iv * 60)
                    if due:
                        self.shuffle_now()
                except Exception as exc:
                    sys.stderr.write(f"Living timer error: {exc}\n")

        threading.Thread(target=loop, daemon=True).start()

    def _tool_result(self, text):
        return {
            "content": [{"type": "text", "text": text}],
            "structuredContent": self.state_payload(),
        }

    def handle_request(self, req):
        method = req.get("method")
        req_id = req.get("id")
        params = req.get("params") or {}

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": params.get("protocolVersion") or DEFAULT_PROTOCOL,
                    "capabilities": {"tools": {}, "resources": {}},
                    "serverInfo": {"name": "living-pantheon", "version": "11.0.0"},
                },
            }

        if method == "notifications/initialized":
            return None

        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        if method == "tools/list":
            tools = [
                {
                    "name": "open_living_deck",
                    "title": "Pantheon Living",
                    "description": "Open the Pantheon Living panel (Concepts A & B: Frame Perchers & Living War-Room Dioramas for Illidan, Sanguinius, Vegeta, Gimi & Anti).",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {
                        "ui": {"resourceUri": APP_URI},
                        "com.google.antigravity/ui": {
                            "entrypoints": [
                                {"type": "aux_pane", "title": "Pantheon Living"},
                                {"type": "global", "title": "Pantheon Living"},
                            ]
                        },
                    },
                },
                {
                    "name": "shuffle_living",
                    "title": "Shuffle Living Scene",
                    "description": "Randomly switch the active Pantheon Living scene right now.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["model", "app"]}},
                },
                {
                    "name": "get_living_state",
                    "title": "Get Living State",
                    "description": "Read current Pantheon Living deck state and thumbnails.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "set_living_scene",
                    "title": "Set Living Scene",
                    "description": "Select a specific Pantheon Living scene ID or step prev/next.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "sceneId": {"type": "string"},
                            "direction": {"type": "string", "enum": ["prev", "next"]},
                        },
                    },
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "set_living_config",
                    "title": "Configure Living Deck",
                    "description": "Update pool filter, layout, size, quotes toggle, or auto-shuffle interval.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "filter": {"type": "string", "enum": ["all", "live25d", "perchers", "dioramas"]},
                            "layout": {"type": "string", "enum": ["split", "center"]},
                            "size": {"type": "string", "enum": ["micro", "tiny", "small", "medium"]},
                            "motion": {"type": "string", "enum": ["calm", "active", "clash"]},
                            "quotes": {"type": "boolean"},
                            "intervalMinutes": {"type": "integer", "enum": [0, 5, 15, 30]},
                        },
                    },
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
            ]
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}

        if method == "tools/call":
            tname = params.get("name")
            targs = params.get("arguments") or {}
            if tname == "open_living_deck":
                cur = self.scenes_by_id[self.state["chatScene"]]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Pantheon Living ready. Active scene: #{cur['num']} {cur['title']} ({self.state['layout']}, {self.state['size']})."
                    ),
                }
            if tname == "get_living_state":
                return {"jsonrpc": "2.0", "id": req_id, "result": self._tool_result("Living state loaded.")}
            if tname == "shuffle_living":
                nc, nh = self.shuffle_now()
                cm = self.scenes_by_id[nc]
                hm = self.scenes_by_id[nh]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Shuffled Living! Chat: #{cm['num']} {cm['title']} | Home: #{hm['num']} {hm['title']}"
                    ),
                }
            if tname == "set_living_scene":
                ns = self.set_scene(scene_id=targs.get("sceneId"), direction=targs.get("direction"))
                cm = self.scenes_by_id[ns]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(f"Active Living scene set to #{cm['num']} {cm['title']}"),
                }
            if tname == "set_living_config":
                self.set_config(
                    filter_val=targs.get("filter"),
                    layout=targs.get("layout"),
                    size=targs.get("size"),
                    motion=targs.get("motion"),
                    quotes=targs.get("quotes"),
                    interval_minutes=targs.get("intervalMinutes"),
                )
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Updated Living config: filter={self.state['filter']}, layout={self.state['layout']}, size={self.state['size']}, motion={self.state['motion']}, quotes={self.state['quotes']}, timer={self.state['intervalMinutes']}m"
                    ),
                }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {tname}"},
            }

        if method == "resources/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "resources": [
                        {
                            "uri": APP_URI,
                            "name": "Pantheon Living Deck",
                            "mimeType": "text/html;profile=mcp-app",
                            "_meta": {"ui": {"prefersBorder": False}},
                        }
                    ]
                },
            }

        if method == "resources/read":
            uri = params.get("uri")
            if uri != APP_URI:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32002, "message": f"Unknown resource: {uri}"},
                }
            with open(self.html_path, "r", encoding="utf-8") as f:
                html_text = f.read()
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "contents": [
                        {"uri": APP_URI, "mimeType": "text/html;profile=mcp-app", "text": html_text}
                    ]
                },
            }

        if req_id is None:
            return None
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }


def main():
    default_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    default_data = os.path.expanduser("~/.gemini/config/vegeta-ultra-ego-data")
    parser = argparse.ArgumentParser()
    parser.add_argument("--plugin_root", default=default_root)
    parser.add_argument("--data_dir", default=default_data)
    parser.add_argument("--render-once", action="store_true")
    args = parser.parse_args()

    srv = LivingDeckServer(args.plugin_root, args.data_dir, static_default=args.render_once)
    if args.render_once:
        sys.stderr.write("Rendered Living live-chatcol.svg, live-home.svg, and themes/pantheon-living.json\n")
        return

    srv.start_timer_thread()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            resp = srv.handle_request(req)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            sys.stderr.write(f"Living RPC error: {exc}\n")
            req_id = None
            try:
                req_id = json.loads(line).get("id")
            except Exception:
                pass
            if req_id is not None:
                sys.stdout.write(
                    json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32603, "message": str(exc)}}) + "\n"
                )
                sys.stdout.flush()


if __name__ == "__main__":
    main()
