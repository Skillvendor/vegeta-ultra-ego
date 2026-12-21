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

APP_URI = "ui://trinity-scenes/deck.html"
DEFAULT_PROTOCOL = "2024-11-05"

TRINITY_DEFS = (
    "<defs>"
    '<radialGradient id="auraGold" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#f59e0b" stop-opacity="0.18"/>'
    '<stop offset="55%" stop-color="#991b1b" stop-opacity="0.08"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="auraSapph" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0.16"/>'
    '<stop offset="55%" stop-color="#7c3aed" stop-opacity="0.08"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="auraPurp" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#a855f7" stop-opacity="0.16"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="eGold" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#f59e0b" stop-opacity="0"/>'
    '<stop offset="68%" stop-color="#fbbf24" stop-opacity="0.18"/>'
    '<stop offset="100%" stop-color="#991b1b" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="eSapph" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0"/>'
    '<stop offset="68%" stop-color="#7dd3fc" stop-opacity="0.16"/>'
    '<stop offset="100%" stop-color="#a855f7" stop-opacity="0"/></linearGradient>'
    '<g id="st"><path d="M0-9C1-2 2-1 9 0C2 1 1 2 0 9C-1 2-2 1-9 0C-2-1-1-2 0-9Z"/></g>'
    '<g id="fe"><path d="M0-10C3-6 4-1 1 8L0 11C-1 6-3 1-2-5C-1-8 0-10 0-10Z" fill="#fde68a" fill-opacity="0.72"/></g>'
    "</defs>"
)

TRINITY_CSS = (
    ".m-float{animation:mFloat 3.6s ease-in-out infinite}"
    ".m-breath{animation:mBreath 3.2s ease-in-out infinite}"
    ".m-cozy{animation:mCozy 4s ease-in-out infinite}"
    ".m-bounce{animation:mBounce 2s ease-in-out infinite}"
    ".m-hammock{animation:mHammock 4.6s ease-in-out infinite}"
    ".m-dash{animation:mDash 2.2s ease-in-out infinite}"
    ".m-shake{animation:mShake 1.4s ease-in-out infinite}"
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
    "@keyframes mFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}"
    "@keyframes mBreath{0%,100%{transform:scaleY(1) translateY(0)}50%{transform:scaleY(1.018) translateY(-2px)}}"
    "@keyframes mCozy{0%,100%{transform:rotate(-.7deg) translateY(0)}50%{transform:rotate(.7deg) translateY(-2.5px)}}"
    "@keyframes mBounce{0%,100%{transform:translateY(0)}45%{transform:translateY(-6px)}60%{transform:translateY(0)}80%{transform:translateY(-2.5px)}}"
    "@keyframes mHammock{0%,100%{transform:rotate(-1.4deg) translateY(0)}50%{transform:rotate(1.4deg) translateY(-3.5px)}}"
    "@keyframes mDash{0%,100%{transform:translateX(-2px)}50%{transform:translateX(2.5px) translateY(-2.5px)}}"
    "@keyframes mShake{0%,100%{transform:translate(0,0)}25%{transform:translate(-1.5px,-1px)}50%{transform:translate(1.5px,0)}75%{transform:translate(-1px,1px)}}"
    "@keyframes fxP{0%,100%{opacity:.28;transform:scale(.92)}50%{opacity:.95;transform:scale(1.12)}}"
    "@keyframes fxRise{0%{opacity:0;transform:translateY(5px) scale(.85)}30%{opacity:.85}100%{opacity:0;transform:translateY(-24px) scale(1.08)}}"
    "@keyframes fxFall{0%{opacity:0;transform:translateY(-14px) rotate(-14deg)}22%{opacity:.85}100%{opacity:0;transform:translateY(34px) rotate(18deg)}}"
    "@keyframes fxRing{0%{opacity:.78;transform:scale(.45)}100%{opacity:0;transform:scale(1.55)}}"
    "@keyframes fxZap{0%,45%,100%{opacity:.2}50%,85%{opacity:1}}"
    "@keyframes fxTw{0%,100%{opacity:.18}50%{opacity:.78}}"
    "@keyframes qFloat{0%,100%{opacity:.8;transform:translateY(0)}50%{opacity:.97;transform:translateY(-2.5px)}}"
    "@media(prefers-reduced-motion:reduce){"
    ".m-float,.m-breath,.m-cozy,.m-bounce,.m-hammock,.m-dash,.m-shake,"
    ".fx-p,.fx-p2,.fx-rise,.fx-rise2,.fx-fall,.fx-fall2,.fx-ring,.fx-zap,"
    ".fx-tw,.fx-tw2,.fx-tw3,.q-l,.q-r,.q-c{animation:none}}"
)

SIZE_PRESETS = {
    "micro": {
        "split_w": 54.0, "split_h": 60.0, "lx": 48, "rx": 816,
        "split_fx": 0.32, "aura_rx": 46, "aura_ry": 36,
        "center_box": 96.0, "center_fx": 0.38,
    },
    "tiny": {
        "split_w": 68.0, "split_h": 74.0, "lx": 56, "rx": 808,
        "split_fx": 0.38, "aura_rx": 56, "aura_ry": 44,
        "center_box": 114.0, "center_fx": 0.44,
    },
    "small": {
        "split_w": 86.0, "split_h": 94.0, "lx": 68, "rx": 796,
        "split_fx": 0.48, "aura_rx": 70, "aura_ry": 54,
        "center_box": 136.0, "center_fx": 0.52,
    },
    "medium": {
        "split_w": 114.0, "split_h": 124.0, "lx": 86, "rx": 778,
        "split_fx": 0.60, "aura_rx": 90, "aura_ry": 68,
        "center_box": 168.0, "center_fx": 0.64,
    },
}

TRINITY_QUOTES = {
    "t01": (("Only angels may fly.", "#fbbf24"), ("Ready to code in zero-G!", "#7dd3fc")),
    "t02": (("Stand firm. The design holds.", "#fbbf24"), ("LGTM! Merging cleanly.", "#a78bfa")),
    "t03": (("Ramen fuels destruction.", "#c084fc"), ("I brought boba. Anti brought coffee.", "#7dd3fc")),
    "t04": (("Power is forged in battle!", "#c084fc"), ("Targeting prod blockers!", "#7dd3fc")),
    "t05": (("Tch... type faster, mortal.", "#c084fc"), ("Take your time—we got you.", "#7dd3fc")),
    "t06": (("I hold the line.", "#fbbf24"), ("Spinning up a mini-agent!", "#fde68a")),
    "t07": (("Rest well. We keep vigil.", "#fbbf24"), ("Zzz... compiling dreams...", "#a78bfa")),
    "t08": (("Hah! Nothing stops a Saiyan!", "#c084fc"), ("Build passed! High five!", "#7dd3fc")),
    "t09": (("Purge every last bug!", "#fbbf24"), ("Bug trapped in zero-G!", "#a78bfa")),
    "t10": (("Victory is ours!", "#fbbf24"), ("Ship it! Legendary deploy!", "#7dd3fc")),
    "t11": (("Late-night council in session.", "#fbbf24"), None),
    "t12": (("The Trinity stands unleashed.", "#c084fc"), None),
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
    py = round(top_y - ph - 9, 1)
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


def trinity_split_fx(tid):
    lfx = '<g transform="translate(-34,-170)"><g class="fx-fall"><use href="#fe"/></g></g>'
    rfx = '<g transform="translate(36,-172)"><g class="fx-p2"><use href="#st" fill="#7dd3fc" transform="scale(.52)"/></g></g>'
    if tid == "t01":
        lfx = (
            '<g transform="translate(-34,-170)"><g class="fx-fall"><use href="#fe"/></g></g>'
            '<g transform="translate(28,-148)"><g class="fx-zap"><use href="#st" fill="#d8b4fe" transform="scale(.52)"/></g></g>'
        )
    elif tid == "t03":
        lfx = '<g transform="translate(24,-96)"><g class="fx-rise"><path d="M0 0C-4-8 4-14 0-22" fill="none" stroke="#f8fafc" stroke-width="2" stroke-linecap="round" opacity=".65"/></g></g>'
        rfx = '<g transform="translate(36,-172)"><g class="fx-p2"><use href="#st" fill="#bae6fd" transform="scale(.52)"/></g></g>'
    elif tid == "t04":
        lfx = (
            '<g transform="translate(-28,-168)"><g class="fx-zap"><use href="#st" fill="#fb923c" transform="scale(.68)"/></g></g>'
            '<g transform="translate(30,-138)"><g class="fx-p"><use href="#st" fill="#d8b4fe" transform="scale(.58)"/></g></g>'
        )
        rfx = '<g transform="translate(34,-152)"><g class="fx-ring"><circle r="18" fill="none" stroke="#7dd3fc" stroke-width="1.8"/></g></g>'
    elif tid == "t05":
        lfx = '<g transform="translate(-44,-146)"><g class="fx-fall"><use href="#fe"/></g></g>'
        rfx = '<g transform="translate(38,-182)"><g class="fx-p"><use href="#st" fill="#bae6fd" transform="scale(.55)"/></g></g>'
    elif tid == "t06":
        lfx = '<g transform="translate(-34,-170)"><g class="fx-fall"><use href="#fe"/></g></g>'
        rfx = '<g transform="translate(42,-166)"><g class="fx-rise"><use href="#st" fill="#fde68a" transform="scale(.52)"/></g></g>'
    elif tid == "t07":
        lfx = '<g transform="translate(28,-148)"><g class="fx-rise"><use href="#st" fill="#c084fc" transform="scale(.52)"/></g></g>'
        rfx = '<g transform="translate(46,-176)"><g class="fx-rise2"><text font-family="sans-serif" font-weight="700" font-size="14" fill="#d8b4fe">z</text></g></g>'
    elif tid == "t08":
        lfx = '<g transform="translate(-32,-192)"><g class="fx-fall"><use href="#st" fill="#fde047" transform="scale(.6)"/></g></g>'
        rfx = '<g transform="translate(34,-192)"><g class="fx-fall2"><use href="#st" fill="#7dd3fc" transform="scale(.6)"/></g></g>'
    elif tid == "t09":
        lfx = (
            '<g transform="translate(-32,-164)"><g class="fx-zap"><use href="#st" fill="#fb923c" transform="scale(.68)"/></g></g>'
            '<g transform="translate(26,-116)"><g class="fx-zap"><use href="#st" fill="#d8b4fe" transform="scale(.58)"/></g></g>'
        )
        rfx = '<g transform="translate(34,-158)"><g class="fx-ring"><circle r="18" fill="none" stroke="#7dd3fc" stroke-width="1.8"/></g></g>'
    elif tid == "t10":
        lfx = '<g transform="translate(-34,-170)"><g class="fx-fall"><use href="#fe"/></g></g>'
        rfx = '<g transform="translate(36,-184)"><g class="fx-fall2"><use href="#st" fill="#fde047" transform="scale(.6)"/></g></g>'
    return lfx, rfx


def trinity_center_fx(tid):
    if tid == "t09":
        return (
            '<g transform="translate(-62,-180)"><g class="fx-zap"><use href="#st" fill="#fb923c" transform="scale(.85)"/></g></g>'
            '<g transform="translate(52,-160)"><g class="fx-ring"><circle r="18" fill="none" stroke="#7dd3fc" stroke-width="1.8"/></g></g>'
        )
    if tid == "t10":
        return (
            '<g transform="translate(-46,-190)"><g class="fx-fall"><use href="#fe"/></g></g>'
            '<g transform="translate(8,-126)"><g class="fx-ring"><circle r="22" fill="none" stroke="#f59e0b" stroke-width="2"/></g><g class="fx-p"><use href="#st" fill="#e879f9" transform="scale(.95)"/></g></g>'
        )
    if tid == "t11":
        return (
            '<g transform="translate(-14,-118)"><g class="fx-rise"><path d="M0 0C-3-7 3-13 0-20" fill="none" stroke="#f8fafc" stroke-width="1.8" stroke-linecap="round" opacity=".6"/></g></g>'
            '<g transform="translate(-78,-178)"><g class="fx-fall"><use href="#fe"/></g></g>'
            '<g transform="translate(74,-186)"><g class="fx-p2"><use href="#st" fill="#7dd3fc" transform="scale(.6)"/></g></g>'
        )
    if tid == "t12":
        return (
            '<g transform="translate(-78,-192)"><g class="fx-fall"><use href="#fe"/></g></g>'
            '<g transform="translate(78,-182)"><g class="fx-fall2"><use href="#fe"/></g></g>'
            '<g transform="translate(-54,-112)"><g class="fx-zap"><use href="#st" fill="#d8b4fe" transform="scale(.75)"/></g></g>'
            '<g transform="translate(66,-126)"><g class="fx-p"><use href="#st" fill="#7dd3fc" transform="scale(.7)"/></g></g>'
        )
    return (
        '<g transform="translate(-62,-180)"><g class="fx-fall"><use href="#fe"/></g></g>'
        '<g transform="translate(64,-182)"><g class="fx-p2"><use href="#st" fill="#7dd3fc" transform="scale(.6)"/></g></g>'
    )


class TrinityDeckServer:
    def __init__(self, plugin_root, data_dir, static_default=False):
        self.plugin_root = os.path.abspath(plugin_root)
        self.trinity_assets = os.path.join(self.plugin_root, "assets", "trinity")
        self.live_dir = os.path.join(self.trinity_assets, "live")
        self.scenes_dir = os.path.join(self.trinity_assets, "scenes")
        self.thumbs_dir = os.path.join(self.scenes_dir, "thumbs")
        self.data_dir = os.path.abspath(data_dir)
        self.state_path = os.path.join(self.data_dir, "trinity_state.json")
        self.html_path = os.path.join(self.plugin_root, "app", "trinity-deck.html")
        self.theme_path = os.path.join(self.plugin_root, "themes", "trinity-companions.json")
        self.lock = threading.RLock()

        with open(os.path.join(self.scenes_dir, "scenes.json"), "r", encoding="utf-8") as f:
            self.scenes = json.load(f)
        self.scenes_by_id = {s["id"]: s for s in self.scenes}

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
            "chatScene": "t05",
            "homeScene": "t11",
            "filter": "all",
            "layout": "split",
            "size": "small",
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
                sys.stderr.write(f"Failed to load trinity_state.json: {exc}\n")
        if st.get("chatScene") not in self.scenes_by_id:
            st["chatScene"] = "t05"
        if st.get("homeScene") not in self.scenes_by_id:
            st["homeScene"] = "t11"
        if st.get("filter") not in ("all", "cozy", "action"):
            st["filter"] = "all"
        if st.get("layout") not in ("split", "center"):
            st["layout"] = "split"
        if st.get("size") not in SIZE_PRESETS:
            st["size"] = "small"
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
        if flt == "cozy":
            return [s["id"] for s in self.scenes if s["category"] == "cozy"]
        if flt == "action":
            return [s["id"] for s in self.scenes if s["category"] == "action"]
        return [s["id"] for s in self.scenes]

    def _read_b64(self, filename):
        with open(os.path.join(self.scenes_dir, filename), "rb") as f:
            return base64.b64encode(f.read()).decode("ascii")

    def _atomic_write_svg(self, rel_name, svg_text):
        data = svg_text.encode("utf-8")
        if len(data) > 524288:
            raise ValueError(f"{rel_name} exceeded 512 KiB ({len(data)} bytes)")
        ET.fromstring(data)
        target = os.path.join(self.trinity_assets, rel_name)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        tmp = target + ".tmp"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, target)

    def _atomic_write_theme_json(self, home_src, chatcol_src):
        theme_obj = {
            "id": "trinity-companions",
            "label": "The Trinity — Sanguinius, Vegeta & Gimi",
            "mode": "dark",
            "seeds": {
                "homeGlow": "#d9770626",
            },
            "wallpapers": {
                "home": {
                    "src": home_src,
                    "rendering": "auto",
                    "opacity": 1,
                },
                "chat": {
                    "src": "assets/trinity/chat-backdrop.svg",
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

    def build_chatcol_svg(self, tid, layout, size="small", quotes=True):
        meta = self.scenes_by_id[tid]
        cfg = SIZE_PRESETS.get(size, SIZE_PRESETS["small"])
        base_cy = 688 if meta["waistUp"] else 682
        q_svg = ""
        qpair = TRINITY_QUOTES.get(tid)
        if layout == "split" and meta["splitable"]:
            lb = self._read_b64(f"{tid}_L.webp")
            rb = self._read_b64(f"{tid}_R.webp")
            lw, lh = meta["leftSize"]
            rw, rh = meta["rightSize"]
            sl = min(cfg["split_w"] / max(lw, 1), cfg["split_h"] / max(lh, 1))
            sr = min(cfg["split_w"] / max(rw, 1), cfg["split_h"] / max(rh, 1))
            dlw, dlh = round(lw * sl, 1), round(lh * sl, 1)
            drw, drh = round(rw * sr, 1), round(rh * sr, 1)
            lx, rx = cfg["lx"], cfg["rx"]
            arx, ary = cfg["aura_rx"], cfg["aura_ry"]
            fxs = cfg["split_fx"]
            aura_cy = round(base_cy - max(dlh, drh) * 0.45, 1)
            lfx, rfx = trinity_split_fx(tid)
            m_class = meta["motion"]
            if quotes and qpair:
                lq, rq = qpair
                if lq:
                    q_svg += render_quote_pill(lq[0], lq[1], lx, base_cy - dlh, "left")
                if rq:
                    q_svg += render_quote_pill(rq[0], rq[1], rx, base_cy - drh, "right")
            body = (
                f'<ellipse cx="{lx}" cy="{aura_cy}" rx="{arx}" ry="{ary}" fill="url(#auraGold)"/>'
                f'<ellipse cx="{rx}" cy="{aura_cy}" rx="{arx}" ry="{ary}" fill="url(#auraSapph)"/>'
                f'<g transform="translate({lx},{base_cy})">'
                f'<g class="{m_class}"><image x="{round(-dlw/2,1)}" y="{round(-dlh,1)}" width="{dlw}" height="{dlh}" href="data:image/webp;base64,{lb}"/></g>'
                f'<g transform="scale({fxs})">{lfx}</g></g>'
                f'<g transform="translate({rx},{base_cy})">'
                f'<g class="{m_class} alt-delay"><image x="{round(-drw/2,1)}" y="{round(-drh,1)}" width="{drw}" height="{drh}" href="data:image/webp;base64,{rb}"/></g>'
                f'<g transform="scale({fxs})">{rfx}</g></g>'
                f"{q_svg}"
            )
        else:
            cb = self._read_b64(f"{tid}.webp")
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
                f'<ellipse cx="432" cy="{aura_cy}" rx="{aura_rx}" ry="{aura_ry}" fill="url(#auraGold)"/>'
                f'<ellipse cx="432" cy="{aura_cy}" rx="{aura_rx}" ry="{aura_ry}" fill="url(#auraSapph)"/>'
                f'<g transform="translate(432,{scene_cy})">'
                f'<g class="{meta["motion"]}"><image x="{-half}" y="{-cbox}" width="{cbox}" height="{cbox}" preserveAspectRatio="xMidYMax meet" href="data:image/webp;base64,{cb}"/></g>'
                f'<g transform="scale({fxs})">{trinity_center_fx(tid)}</g></g>'
                f"{q_svg}"
            )

        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"{TRINITY_DEFS}<style>{TRINITY_CSS}</style>"
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 864 800" preserveAspectRatio="xMidYMax meet">'
            '<rect x="1.5" y="0" width="1.2" height="800" fill="url(#eGold)"/>'
            '<rect x="861.3" y="0" width="1.2" height="800" fill="url(#eSapph)"/>'
            f"{body}</svg></svg>"
        )

    def build_home_svg(self, tid):
        meta = self.scenes_by_id[tid]
        hb = self._read_b64(f"{tid}.webp")
        star_pts = [
            (92, 46, "fx-tw", 0.34, "#fde68a"), (218, 38, "fx-tw2", 0.25, "#dbeafe"),
            (366, 60, "fx-tw3", 0.32, "#d8b4fe"), (736, 52, "fx-tw", 0.32, "#7dd3fc"),
            (886, 40, "fx-tw2", 0.26, "#fde68a"), (1008, 56, "fx-tw3", 0.34, "#bae6fd"),
            (292, 134, "fx-tw2", 0.22, "#fde68a"), (812, 128, "fx-tw", 0.24, "#e9d5ff"),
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
            f"{TRINITY_DEFS}<style>{TRINITY_CSS}</style>"
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1100 620" preserveAspectRatio="xMidYMin meet">'
            '<ellipse cx="260" cy="145" rx="280" ry="150" fill="url(#auraGold)"/>'
            '<ellipse cx="550" cy="175" rx="240" ry="140" fill="url(#auraPurp)"/>'
            '<ellipse cx="840" cy="145" rx="280" ry="150" fill="url(#auraSapph)"/>'
            f"{stars}{feathers}"
            '<g transform="translate(550,276)">'
            f'<g class="{meta["motion"]}"><image x="-115" y="-230" width="230" height="230" preserveAspectRatio="xMidYMax meet" href="data:image/webp;base64,{hb}"/></g>'
            f'<g transform="scale(0.86)">{trinity_center_fx(tid)}</g></g></svg></svg>'
        )

    def render_live_svgs(self, static_default=False):
        with self.lock:
            chat_svg = self.build_chatcol_svg(self.state["chatScene"], self.state["layout"], self.state["size"], self.state["quotes"])
            home_svg = self.build_home_svg(self.state["homeScene"])
            if static_default:
                self._atomic_write_svg("live-chatcol.svg", chat_svg)
                self._atomic_write_svg("live-home.svg", home_svg)
                self._atomic_write_theme_json("assets/trinity/live-home.svg", "assets/trinity/live-chatcol.svg")
            else:
                rev = max(0, int(self.state.get("rev", 0))) + 1
                self.state["rev"] = rev
                self._save_state()
                os.makedirs(self.live_dir, exist_ok=True)
                chat_rel = f"live/chatcol-{rev}.svg"
                home_rel = f"live/home-{rev}.svg"
                self._atomic_write_svg(chat_rel, chat_svg)
                self._atomic_write_svg(home_rel, home_svg)
                self._atomic_write_theme_json(f"assets/trinity/{home_rel}", f"assets/trinity/{chat_rel}")
                self._prune_live_svgs()

    def state_payload(self):
        with self.lock:
            scenes_out = [
                {
                    "id": s["id"],
                    "num": s["num"],
                    "title": s["title"],
                    "category": s["category"],
                    "waistUp": s["waistUp"],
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
            choices = [tid for tid in pool if tid != cur] or pool
            new_chat = random.choice(choices)
            home_choices = [tid for tid in pool if tid != new_chat] or pool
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

    def set_config(self, filter_val=None, layout=None, size=None, quotes=None, interval_minutes=None):
        with self.lock:
            if filter_val in ("all", "cozy", "action"):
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
                    sys.stderr.write(f"Trinity timer error: {exc}\n")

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
                    "capabilities": {
                        "tools": {},
                        "resources": {},
                    },
                    "serverInfo": {
                        "name": "trinity-scenes",
                        "version": "9.0.0",
                    },
                },
            }

        if method == "notifications/initialized":
            return None

        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        if method == "tools/list":
            tools = [
                {
                    "name": "open_trinity_deck",
                    "title": "Trinity Scenes",
                    "description": "Open the Trinity Scenes panel (Sanguinius, Ultra Ego Vegeta, Gimi & Anti) to shuffle, pick any of the 12 scenes, toggle Left & Right Split vs Center, adjust Tiny/Small/Medium size, and control the auto-shuffle timer.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {
                        "ui": {"resourceUri": APP_URI},
                        "com.google.antigravity/ui": {
                            "entrypoints": [
                                {"type": "aux_pane", "title": "Trinity Scenes"},
                                {"type": "global", "title": "Trinity Scenes"},
                            ]
                        },
                    },
                },
                {
                    "name": "shuffle_trinity",
                    "title": "Shuffle Trinity Scene",
                    "description": "Randomly switch the active Trinity wallpaper scene right now.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["model", "app"]}},
                },
                {
                    "name": "get_trinity_state",
                    "title": "Get Trinity State",
                    "description": "Read current Trinity scene deck state and thumbnails.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "set_trinity_scene",
                    "title": "Set Trinity Scene",
                    "description": "Select a specific Trinity scene ID or step prev/next.",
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
                    "name": "set_trinity_config",
                    "title": "Configure Trinity Deck",
                    "description": "Update pool filter, layout, size, or auto-shuffle interval.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "filter": {"type": "string", "enum": ["all", "cozy", "action"]},
                            "layout": {"type": "string", "enum": ["split", "center"]},
                            "size": {"type": "string", "enum": ["micro", "tiny", "small", "medium"]},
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
            if tname == "open_trinity_deck":
                cur = self.scenes_by_id[self.state["chatScene"]]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Trinity Scenes ready. Active chat scene: #{cur['num']} {cur['title']} ({self.state['layout']}, {self.state['size']})."
                    ),
                }
            if tname == "get_trinity_state":
                return {"jsonrpc": "2.0", "id": req_id, "result": self._tool_result("Trinity state loaded.")}
            if tname == "shuffle_trinity":
                nc, nh = self.shuffle_now()
                cm = self.scenes_by_id[nc]
                hm = self.scenes_by_id[nh]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Shuffled Trinity! Chat: #{cm['num']} {cm['title']} | Home: #{hm['num']} {hm['title']}"
                    ),
                }
            if tname == "set_trinity_scene":
                ns = self.set_scene(scene_id=targs.get("sceneId"), direction=targs.get("direction"))
                cm = self.scenes_by_id[ns]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(f"Active Trinity scene set to #{cm['num']} {cm['title']}"),
                }
            if tname == "set_trinity_config":
                self.set_config(
                    filter_val=targs.get("filter"),
                    layout=targs.get("layout"),
                    size=targs.get("size"),
                    quotes=targs.get("quotes"),
                    interval_minutes=targs.get("intervalMinutes"),
                )
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Updated Trinity config: filter={self.state['filter']}, layout={self.state['layout']}, size={self.state['size']}, timer={self.state['intervalMinutes']}m"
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
                            "name": "Trinity Scenes Deck",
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
                        {
                            "uri": APP_URI,
                            "mimeType": "text/html;profile=mcp-app",
                            "text": html_text,
                        }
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

    srv = TrinityDeckServer(args.plugin_root, args.data_dir, static_default=args.render_once)
    if args.render_once:
        sys.stderr.write("Rendered Trinity live-chatcol.svg, live-home.svg, and themes/trinity-companions.json\n")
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
            sys.stderr.write(f"Trinity RPC error: {exc}\n")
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
