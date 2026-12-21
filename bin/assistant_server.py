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

APP_URI = "ui://pantheon-assistant/deck.html"
DEFAULT_PROTOCOL = "2024-11-05"

ASSIST_DEFS = (
    "<defs>"
    '<radialGradient id="auraBoyL" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#a855f7" stop-opacity="0.16"/>'
    '<stop offset="52%" stop-color="#10b981" stop-opacity="0.1"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="auraTwinR" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0.17"/>'
    '<stop offset="55%" stop-color="#6366f1" stop-opacity="0.08"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="bubFill" cx="34%" cy="30%" r="65%">'
    '<stop offset="0%" stop-color="#e0f2fe" stop-opacity="0.28"/>'
    '<stop offset="55%" stop-color="#a78bfa" stop-opacity="0.16"/>'
    '<stop offset="100%" stop-color="#fde68a" stop-opacity="0.22"/></radialGradient>'
    '<linearGradient id="eBoyL" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#f59e0b" stop-opacity="0"/>'
    '<stop offset="45%" stop-color="#10b981" stop-opacity="0.18"/>'
    '<stop offset="80%" stop-color="#a855f7" stop-opacity="0.16"/>'
    '<stop offset="100%" stop-color="#9333ea" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="eTwinR" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0"/>'
    '<stop offset="68%" stop-color="#7dd3fc" stop-opacity="0.18"/>'
    '<stop offset="100%" stop-color="#a855f7" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="hakBeam" x1="0" y1="1" x2="0" y2="0">'
    '<stop offset="0%" stop-color="#f5d0fe" stop-opacity="0.92"/>'
    '<stop offset="55%" stop-color="#a855f7" stop-opacity="0.58"/>'
    '<stop offset="100%" stop-color="#a855f7" stop-opacity="0"/></linearGradient>'
    '<g id="st"><path d="M0-9C1-2 2-1 9 0C2 1 1 2 0 9C-1 2-2 1-9 0C-2-1-1-2 0-9Z"/></g>'
    '<g id="fe"><path d="M0-10C3-6 4-1 1 8L0 11C-1 6-3 1-2-5C-1-8 0-10 0-10Z" fill="#fde68a" fill-opacity="0.72"/></g>'
    '<g id="bClash">'
    '<circle r="22" fill="none" stroke="#fef08a" stroke-width="2.2" stroke-opacity="0.88"/>'
    '<circle r="13" fill="none" stroke="#34d399" stroke-width="1.8" stroke-opacity="0.85"/>'
    '<path d="M-22-18L22 18M22-18L-22 18" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>'
    '<path d="M-18-14L18 14M18-14L-18 14" stroke="#f59e0b" stroke-width="4.5" stroke-opacity="0.45" stroke-linecap="round"/>'
    '<use href="#st" fill="#ffffff" transform="scale(1.25)"/>'
    "</g>"
    '<g id="bHakai">'
    '<circle r="9" fill="#9333ea" fill-opacity="0.58"/>'
    '<circle r="4.6" fill="#f5d0fe"/>'
    '<path d="M-12-5L-5-2L-8 5M4-6L10-2L6 6" fill="none" stroke="#e9d5ff" stroke-width="1.3" stroke-linecap="round"/>'
    "</g>"
    '<g id="bFel">'
    '<path d="M-9-12C6-8 11-2 11 0C11 2 6 8 -9 12C-2 5 0 2 0 0C0-2-2-5-9-12Z" fill="#34d399" fill-opacity="0.9"/>'
    '<path d="M-4-8C4-4 7-1 7 0C7 1 4 4 -4 8C0 3 2 1 2 0C2-1 0-3-4-8Z" fill="#d1fae5"/>'
    "</g>"
    '<g id="bGold">'
    '<path d="M-9-12C6-8 11-2 11 0C11 2 6 8 -9 12C-2 5 0 2 0 0C0-2-2-5-9-12Z" fill="#f59e0b" fill-opacity="0.9"/>'
    '<path d="M-4-8C4-4 7-1 7 0C7 1 4 4 -4 8C0 3 2 1 2 0C2-1 0-3-4-8Z" fill="#fef9c3"/>'
    "</g>"
    '<g id="bBarrier">'
    '<polygon points="0,-34 26,-17 26,17 0,34 -26,17 -26,-17" fill="#a78bfa" fill-opacity="0.16" stroke="#fde68a" stroke-width="2" stroke-opacity="0.88"/>'
    '<polygon points="0,-24 18,-12 18,12 0,24 -18,12 -18,-12" fill="none" stroke="#c084fc" stroke-width="1.2" stroke-opacity="0.78"/>'
    "</g>"
    "</defs>"
)

ASSIST_CSS = (
    ".tw-calm{animation:twCalm 4s ease-in-out infinite}"
    ".q-l{animation:qFloat 5s ease-in-out infinite}"
    ".q-r{animation:qFloat 5s ease-in-out -2.5s infinite}"
    ".f-sang-dive{animation:fSangDive 2.9s ease-in-out infinite}"
    ".f-ill-rush{animation:fIllRush 2.9s ease-in-out infinite}"
    ".f-veg-hop{animation:fVegHop 2.5s ease-in-out infinite}"
    ".f-sang-duel{animation:fSangDuel 2.4s ease-in-out infinite}"
    ".f-ill-duel{animation:fIllDuel 2.4s ease-in-out infinite}"
    ".f-veg-blast{animation:fVegBlast 2.6s ease-in-out infinite}"
    ".f-veg-dash{animation:fVegDash 2.7s ease-in-out infinite}"
    ".f-ill-flip{animation:fIllFlip 2.7s ease-in-out infinite}"
    ".f-sang-ref{animation:fSangRef 3.8s ease-in-out infinite}"
    ".f-bub-v{animation:fBubV 3.1s ease-in-out infinite}"
    ".f-bub-i{animation:fBubI 2.8s ease-in-out -1.1s infinite}"
    ".f-boink-v{animation:fBoinkV 2.4s ease-in-out infinite}"
    ".f-boink-i{animation:fBoinkI 2.4s ease-in-out -.9s infinite}"
    ".f-bar-pulse{animation:fBarPulse 2.4s ease-in-out infinite}"
    ".f-orb-fly{animation:fOrbFly 4.8s ease-in-out infinite}"
    ".f-clash-1{animation:fClash1 2.9s ease-out infinite}"
    ".f-clash-2{animation:fClash2 2.4s ease-out infinite}"
    ".f-shot-v{animation:fShotV 2.5s cubic-bezier(.3,.1,.7,.9) infinite}"
    ".f-shot-f{animation:fShotF 2.7s cubic-bezier(.3,.1,.7,.9) -1.2s infinite}"
    ".f-shot-g{animation:fShotG 2.9s ease-in-out -.6s infinite}"
    ".f-pillar{animation:fPillar 2.6s ease-out infinite}"
    ".f-spark{animation:fSpark 1.4s steps(2,end) infinite}"
    ".f-fe{animation:fFe 3.6s ease-in-out infinite}"
    ".spd-chaos{animation-duration:1.75s!important}"
    ".spd-chill{animation-duration:5.2s!important}"
    "@keyframes twCalm{0%,100%{transform:translateY(0)}50%{transform:translateY(-2.5px)}}"
    "@keyframes qFloat{0%,100%{opacity:.82;transform:translateY(0)}50%{opacity:.98;transform:translateY(-2.5px)}}"
    "@keyframes fSangDive{0%,100%{transform:translate(0,0) rotate(-4deg)}42%{transform:translate(66px,46px) rotate(12deg)}54%{transform:translate(56px,36px) rotate(-6deg)}78%{transform:translate(-8px,-12px) rotate(-8deg)}}"
    "@keyframes fIllRush{0%,100%{transform:translate(0,0) scaleX(-1) rotate(-3deg)}42%{transform:translate(-64px,-40px) scaleX(-1) rotate(14deg)}54%{transform:translate(-52px,-30px) scaleX(-1) rotate(-8deg)}78%{transform:translate(10px,10px) scaleX(-1) rotate(-4deg)}}"
    "@keyframes fVegHop{0%,100%{transform:translate(0,0) rotate(0deg)}28%{transform:translate(42px,-16px) rotate(6deg)}52%{transform:translate(84px,-4px) rotate(-4deg)}76%{transform:translate(26px,-12px) rotate(4deg)}}"
    "@keyframes fSangDuel{0%,100%{transform:translate(0,0) rotate(-6deg)}44%{transform:translate(78px,32px) rotate(14deg)}56%{transform:translate(62px,22px) rotate(-8deg)}}"
    "@keyframes fIllDuel{0%,100%{transform:translate(0,0) scaleX(-1) rotate(-6deg)}44%{transform:translate(-78px,-30px) scaleX(-1) rotate(14deg)}56%{transform:translate(-62px,-20px) scaleX(-1) rotate(-8deg)}}"
    "@keyframes fVegBlast{0%,100%{transform:translate(0,0) scale(1)}35%{transform:translate(18px,-10px) scale(1.06)}55%{transform:translate(12px,-4px) scale(1.02)}}"
    "@keyframes fVegDash{0%,100%{transform:translate(0,0)}36%{transform:translate(56px,-10px) rotate(6deg)}50%{transform:translate(38px,0) rotate(-4deg)}78%{transform:translate(-8px,-4px)}}"
    "@keyframes fIllFlip{0%,100%{transform:translate(0,0) scaleX(-1)}36%{transform:translate(-52px,-22px) scaleX(-1) rotate(10deg)}50%{transform:translate(-34px,-6px) scaleX(-1) rotate(-6deg)}78%{transform:translate(12px,-14px) scaleX(-1)}}"
    "@keyframes fSangRef{0%,100%{transform:translate(0,0) rotate(-2deg)}50%{transform:translate(12px,-18px) rotate(2deg)}}"
    "@keyframes fBubV{0%,100%{transform:translate(0,0) rotate(-4deg)}25%{transform:translate(-5px,-10px) rotate(6deg)}50%{transform:translate(5px,-14px) rotate(-6deg)}75%{transform:translate(-4px,-6px) rotate(5deg)}}"
    "@keyframes fBubI{0%,100%{transform:translate(0,0) scaleX(-1) rotate(4deg)}25%{transform:translate(5px,-12px) scaleX(-1) rotate(-6deg)}50%{transform:translate(-5px,-16px) scaleX(-1) rotate(6deg)}75%{transform:translate(4px,-8px) scaleX(-1) rotate(-4deg)}}"
    "@keyframes fBoinkV{0%,100%{transform:translate(0,0) rotate(0)}38%{transform:translate(76px,-8px) rotate(9deg)}46%{transform:translate(66px,-12px) rotate(-14deg)}66%{transform:translate(-10px,2px) rotate(-6deg)}}"
    "@keyframes fBoinkI{0%,100%{transform:translate(0,0) scaleX(-1) rotate(0)}38%{transform:translate(-70px,-14px) scaleX(-1) rotate(10deg)}46%{transform:translate(-56px,-18px) scaleX(-1) rotate(-14deg)}66%{transform:translate(10px,2px) scaleX(-1) rotate(-5deg)}}"
    "@keyframes fBarPulse{0%,34%,100%{opacity:.62;transform:scale(.94)}44%{opacity:1;transform:scale(1.14)}58%{opacity:.78;transform:scale(1)}}"
    "@keyframes fOrbFly{0%,15%{opacity:0;transform:translate(0,0) scale(.5)}26%{opacity:.95;transform:translate(-140px,-14px) scale(1)}76%{opacity:.95;transform:translate(-510px,-24px) scale(1.1)}88%,100%{opacity:0;transform:translate(-560px,-28px) scale(1.4)}}"
    "@keyframes fClash1{0%,36%{opacity:0;transform:scale(.25) rotate(-18deg)}44%{opacity:1;transform:scale(1.18) rotate(8deg)}56%{opacity:.75;transform:scale(1.55) rotate(26deg)}66%,100%{opacity:0;transform:scale(1.85) rotate(38deg)}}"
    "@keyframes fClash2{0%,38%{opacity:0;transform:scale(.25) rotate(18deg)}46%{opacity:1;transform:scale(1.22) rotate(-8deg)}58%{opacity:.75;transform:scale(1.6) rotate(-24deg)}68%,100%{opacity:0;transform:scale(1.9) rotate(-36deg)}}"
    "@keyframes fShotV{0%,18%{opacity:0;transform:translate(0,0) scale(.5)}28%{opacity:1;transform:translate(28px,-14px) scale(1)}70%{opacity:1;transform:translate(128px,-64px) scale(1.1)}82%,100%{opacity:0;transform:translate(148px,-76px) scale(1.4)}}"
    "@keyframes fShotF{0%,18%{opacity:0;transform:translate(0,0) scaleX(-1) scale(.5)}28%{opacity:1;transform:translate(-24px,8px) scaleX(-1) scale(1)}70%{opacity:1;transform:translate(-124px,44px) scaleX(-1) scale(1.1)}82%,100%{opacity:0;transform:translate(-144px,52px) scaleX(-1) scale(1.35)}}"
    "@keyframes fShotG{0%,22%{opacity:0;transform:translate(0,0) scale(.5)}34%{opacity:1;transform:translate(24px,16px) scale(1)}74%{opacity:1;transform:translate(116px,72px) scale(1.08)}86%,100%{opacity:0;transform:translate(132px,82px) scale(1.3)}}"
    "@keyframes fPillar{0%,28%,100%{opacity:0;transform:scaleY(.2)}42%{opacity:.95;transform:scaleY(1.08)}58%{opacity:.7;transform:scaleY(1)}72%{opacity:0;transform:scaleY(.4)}}"
    "@keyframes fSpark{0%,45%,100%{opacity:.2}50%,85%{opacity:1}}"
    "@keyframes fFe{0%{opacity:0;transform:translateY(-14px) rotate(-14deg)}22%{opacity:.85}100%{opacity:0;transform:translateY(34px) rotate(18deg)}}"
    "@media(prefers-reduced-motion:reduce){"
    ".tw-calm,.q-l,.q-r,.f-sang-dive,.f-ill-rush,.f-veg-hop,.f-sang-duel,.f-ill-duel,"
    ".f-veg-blast,.f-veg-dash,.f-ill-flip,.f-sang-ref,.f-bub-v,.f-bub-i,.f-boink-v,"
    ".f-boink-i,.f-bar-pulse,.f-orb-fly,.f-clash-1,.f-clash-2,.f-shot-v,.f-shot-f,"
    ".f-shot-g,.f-pillar,.f-spark,.f-fe{animation:none}"
    ".f-clash-1,.f-clash-2,.f-shot-v,.f-shot-f,.f-shot-g,.f-pillar,.f-orb-fly{opacity:0}}"
)

SIZE_PRESETS = {
    "micro": {"tw_w": 96.0, "tw_h": 74.0, "rx": 782, "boy_scale": 0.62},
    "tiny": {"tw_w": 116.0, "tw_h": 90.0, "rx": 772, "boy_scale": 0.74},
    "small": {"tw_w": 144.0, "tw_h": 112.0, "rx": 756, "boy_scale": 0.90},
    "medium": {"tw_w": 182.0, "tw_h": 142.0, "rx": 738, "boy_scale": 1.12},
}

ASSIST_QUOTES = {
    "a01": (("Out of my way, Demon!", "#c084fc"), ("Ignore them—your code looks great!", "#7dd3fc")),
    "a02": (("Only angels own this sky!", "#fbbf24"), ("Noted! Ready when you are.", "#7dd3fc")),
    "a03": (("Feel the hatred of 10,000 builds!", "#34d399"), ("All checks green—nice work!", "#7dd3fc")),
    "a04": (("Hakai! Both of you, step aside!", "#c084fc"), ("Boba break? You earned it!", "#7dd3fc")),
    "a05": (("Hey! Let me out of this bubble!", "#c084fc"), ("Shhh! Dev is coding!", "#a78bfa")),
    "a06": (("A barrier?! I'll shatter it!", "#34d399"), ("Boys, please—we're shipping!", "#7dd3fc")),
    "a07": (("One more round, Saiyan!", "#34d399"), ("Take your time—late-night focus.", "#7dd3fc")),
    "a08": (("Fine... truce until next PR.", "#c084fc"), ("Build passed! High five!", "#7dd3fc")),
}


def render_quote_pill(text, accent, anchor_x, top_y, side):
    safe = xml_escape(text)
    pw = max(100, min(224, int(len(text) * 5.05) + 22))
    ph = 20
    if side == "left":
        px = 12.0
        cls = "q-l"
    else:
        px = round(852.0 - pw, 1)
        cls = "q-r"
    py = round(max(14.0, top_y - ph - 9), 1)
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


def fit_dim(wh, max_w, max_h):
    w, h = wh
    sc = min(max_w / max(w, 1), max_h / max(h, 1))
    return round(w * sc, 1), round(h * sc, 1)


class AssistantDeckServer:
    def __init__(self, plugin_root, data_dir, static_default=False):
        self.plugin_root = os.path.abspath(plugin_root)
        self.pack_assets = os.path.join(self.plugin_root, "assets", "assistant")
        self.live_dir = os.path.join(self.pack_assets, "live")
        self.scenes_dir = os.path.join(self.pack_assets, "scenes")
        self.thumbs_dir = os.path.join(self.scenes_dir, "thumbs")
        self.sprites_dir = os.path.join(self.pack_assets, "sprites")
        self.data_dir = os.path.abspath(data_dir)
        self.state_path = os.path.join(self.data_dir, "assistant_state.json")
        self.html_path = os.path.join(self.plugin_root, "app", "assistant-deck.html")
        self.theme_path = os.path.join(self.plugin_root, "themes", "pantheon-assistant.json")
        self.lock = threading.RLock()

        with open(os.path.join(self.scenes_dir, "scenes.json"), "r", encoding="utf-8") as f:
            self.scenes = json.load(f)
        self.scenes_by_id = {s["id"]: s for s in self.scenes}

        self.thumb_b64 = {}
        for s in self.scenes:
            with open(os.path.join(self.thumbs_dir, f"{s['id']}.webp"), "rb") as f:
                self.thumb_b64[s["id"]] = base64.b64encode(f.read()).decode("ascii")

        with open(os.path.join(self.sprites_dir, "sprites.json"), "r", encoding="utf-8") as f:
            self.sprites_meta = json.load(f)
        self.sprites_b64 = {}
        for k in ("hero_sanguinius", "hero_illidan", "hero_vegeta"):
            with open(os.path.join(self.sprites_dir, f"{k}.webp"), "rb") as f:
                self.sprites_b64[k] = base64.b64encode(f.read()).decode("ascii")

        os.makedirs(self.data_dir, exist_ok=True)
        self.state = self._load_state()
        self.render_live_svgs(static_default=static_default)

    def _default_state(self):
        return {
            "chatScene": "a01",
            "homeScene": "a05",
            "filter": "all",
            "fight": "lively",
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
                sys.stderr.write(f"Failed to load assistant_state.json: {exc}\n")
        if st.get("chatScene") not in self.scenes_by_id:
            st["chatScene"] = "a01"
        if st.get("homeScene") not in self.scenes_by_id:
            st["homeScene"] = "a05"
        if st.get("filter") not in ("all", "brawl", "breakup"):
            st["filter"] = "all"
        if st.get("fight") not in ("chill", "lively", "chaos"):
            st["fight"] = "lively"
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
        if flt in ("brawl", "breakup"):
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
            "id": "pantheon-assistant",
            "label": "The Pantheon — Coding Assistant (Gemi & Anti)",
            "mode": "dark",
            "seeds": {
                "homeGlow": "#38bdf826",
            },
            "wallpapers": {
                "home": {"src": home_src, "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/assistant/chat-backdrop.svg", "rendering": "auto", "opacity": 1},
                "chatColumn": {"src": chatcol_src, "rendering": "auto", "opacity": 0.72},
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

    def _boy_node(self, key, mw, mh, ax, ay, cls, speed_cls, bubble=False):
        dw, dh = fit_dim(self.sprites_meta[key], mw, mh)
        bub_svg = ""
        if bubble:
            br = round(max(dw, dh) * 0.56, 1)
            bub_svg = (
                f'<circle cx="0" cy="{round(-dh * 0.5, 1)}" r="{br}" '
                'fill="url(#bubFill)" stroke="#e9d5ff" stroke-width="1.6" stroke-opacity="0.78"/>'
                f'<ellipse cx="{round(-br * 0.34, 1)}" cy="{round(-dh * 0.5 - br * 0.34, 1)}" rx="{round(br * 0.22, 1)}" ry="{round(br * 0.12, 1)}" '
                'fill="#ffffff" fill-opacity="0.45" transform="rotate(-25)"/>'
            )
        return (
            f'<g transform="translate({ax},{ay})">'
            f'<g class="{cls}{speed_cls}">'
            f'<image x="{round(-dw/2,1)}" y="{round(-dh,1)}" width="{dw}" height="{dh}" href="data:image/webp;base64,{self.sprites_b64[key]}"/>'
            f"{bub_svg}</g></g>"
        )

    def _build_boys_arena(self, fight_mode, bs, fight_speed):
        spd = " spd-chaos" if fight_speed == "chaos" else (" spd-chill" if fight_speed == "chill" else "")
        parts = [f'<ellipse cx="122" cy="596" rx="{round(108*bs,1)}" ry="{round(86*bs,1)}" fill="url(#auraBoyL)"/>']
        top_y = round(504 - 78 * bs, 1)

        if fight_mode == "brawl_3way":
            parts.append(self._boy_node("hero_sanguinius", 72 * bs, 84 * bs, 56, 540, "f-sang-dive", spd))
            parts.append(self._boy_node("hero_illidan", 78 * bs, 80 * bs, 198, 622, "f-ill-rush", spd))
            parts.append(self._boy_node("hero_vegeta", 62 * bs, 76 * bs, 64, 688, "f-veg-hop", spd))
            parts.append(f'<g transform="translate(128,582)"><g class="f-clash-1{spd}"><use href="#bClash"/></g></g>')
            parts.append(f'<g transform="translate(86,650)"><g class="f-shot-v{spd}"><use href="#bHakai"/></g></g>')
            parts.append(f'<g transform="translate(184,580)"><g class="f-shot-f{spd}"><use href="#bFel"/></g></g>')
            parts.append(f'<g transform="translate(74,518)"><g class="f-shot-g{spd}"><use href="#bGold"/></g></g>')
            top_y = round(540 - 84 * bs, 1)

        elif fight_mode == "aerial_duel":
            parts.append(self._boy_node("hero_sanguinius", 74 * bs, 86 * bs, 52, 518, "f-sang-duel", spd))
            parts.append(self._boy_node("hero_illidan", 80 * bs, 82 * bs, 212, 586, "f-ill-duel", spd))
            parts.append(self._boy_node("hero_vegeta", 62 * bs, 76 * bs, 128, 690, "f-veg-blast", spd))
            parts.append(f'<g transform="translate(132,548)"><g class="f-clash-2{spd}"><use href="#bClash"/></g></g>')
            parts.append(f'<g transform="translate(128,632)"><g class="f-pillar{spd}"><rect x="-12" y="-110" width="24" height="110" rx="12" fill="url(#hakBeam)"/></g></g>')
            parts.append(f'<g transform="translate(64,496)"><g class="f-fe"><use href="#fe"/></g></g>')
            top_y = round(518 - 86 * bs, 1)

        elif fight_mode == "veg_vs_ill":
            parts.append(self._boy_node("hero_sanguinius", 68 * bs, 80 * bs, 124, 514, "f-sang-ref", spd))
            parts.append(self._boy_node("hero_vegeta", 66 * bs, 80 * bs, 54, 688, "f-veg-dash", spd))
            parts.append(self._boy_node("hero_illidan", 80 * bs, 82 * bs, 206, 678, "f-ill-flip", spd))
            parts.append(f'<g transform="translate(74,644)"><g class="f-shot-v{spd}"><use href="#bHakai"/></g></g>')
            parts.append(f'<g transform="translate(188,632)"><g class="f-shot-f{spd}"><use href="#bFel"/></g></g>')
            parts.append(f'<g transform="translate(132,638)"><g class="f-clash-1{spd}"><use href="#bClash" transform="scale(.86)"/></g></g>')
            top_y = round(514 - 80 * bs, 1)

        elif fight_mode == "hakai_pillar":
            parts.append(self._boy_node("hero_sanguinius", 70 * bs, 82 * bs, 54, 536, "f-sang-dive", spd))
            parts.append(self._boy_node("hero_illidan", 78 * bs, 80 * bs, 198, 558, "f-ill-rush", spd))
            parts.append(self._boy_node("hero_vegeta", 68 * bs, 82 * bs, 124, 690, "f-veg-blast", spd))
            parts.append(f'<g transform="translate(124,626)"><g class="f-pillar{spd}"><rect x="-15" y="-128" width="30" height="128" rx="15" fill="url(#hakBeam)"/></g></g>')
            parts.append(f'<g transform="translate(124,524)"><g class="f-clash-2{spd}"><use href="#bClash" transform="scale(1.05)"/></g></g>')
            parts.append(f'<g transform="translate(68,522)"><g class="f-shot-g{spd}"><use href="#bGold"/></g></g>')
            top_y = round(536 - 82 * bs, 1)

        elif fight_mode == "bubble_timeout":
            parts.append(self._boy_node("hero_sanguinius", 70 * bs, 82 * bs, 58, 554, "f-sang-ref", spd))
            parts.append(self._boy_node("hero_vegeta", 58 * bs, 70 * bs, 118, 678, "f-bub-v", spd, bubble=True))
            parts.append(self._boy_node("hero_illidan", 70 * bs, 72 * bs, 198, 616, "f-bub-i", spd, bubble=True))
            parts.append(f'<g transform="translate(670,640)"><g class="f-orb-fly{spd}"><circle r="10" fill="url(#bubFill)" stroke="#fde68a" stroke-width="1.4"/></g></g>')
            top_y = round(554 - 82 * bs, 1)

        elif fight_mode == "barrier_boink":
            parts.append(self._boy_node("hero_sanguinius", 68 * bs, 80 * bs, 130, 522, "f-sang-ref", spd))
            parts.append(self._boy_node("hero_vegeta", 62 * bs, 76 * bs, 54, 686, "f-boink-v", spd))
            parts.append(self._boy_node("hero_illidan", 76 * bs, 78 * bs, 212, 680, "f-boink-i", spd))
            parts.append(f'<g transform="translate(132,638)"><g class="f-bar-pulse{spd}"><use href="#bBarrier"/></g></g>')
            parts.append(f'<g transform="translate(132,638)"><g class="f-clash-2{spd}"><use href="#bClash" transform="scale(.78)"/></g></g>')
            top_y = round(522 - 80 * bs, 1)

        elif fight_mode == "night_spar":
            parts.append(self._boy_node("hero_sanguinius", 70 * bs, 82 * bs, 56, 540, "f-sang-duel", spd))
            parts.append(self._boy_node("hero_illidan", 76 * bs, 78 * bs, 204, 610, "f-ill-duel", spd))
            parts.append(self._boy_node("hero_vegeta", 62 * bs, 76 * bs, 68, 688, "f-veg-dash", spd))
            parts.append(f'<g transform="translate(134,578)"><g class="f-clash-1{spd}"><use href="#bClash" transform="scale(.9)"/></g></g>')
            parts.append(f'<g transform="translate(92,644)"><g class="f-shot-v{spd}"><use href="#bHakai"/></g></g>')
            parts.append(f'<g transform="translate(182,616)"><g class="f-shot-f{spd}"><use href="#bFel"/></g></g>')
            top_y = round(540 - 82 * bs, 1)

        else:
            # ceasefire
            parts.append(self._boy_node("hero_sanguinius", 74 * bs, 86 * bs, 130, 626, "f-sang-ref", spd))
            parts.append(self._boy_node("hero_vegeta", 60 * bs, 74 * bs, 58, 688, "f-veg-blast", spd))
            parts.append(self._boy_node("hero_illidan", 74 * bs, 76 * bs, 206, 684, "f-ill-flip", spd))
            parts.append(f'<g transform="translate(130,654)"><g class="f-spark"><use href="#st" fill="#fde047" transform="scale(.75)"/></g></g>')
            parts.append(f'<g transform="translate(86,650)"><g class="f-spark"><use href="#st" fill="#c084fc" transform="scale(.58)"/></g></g>')
            parts.append(f'<g transform="translate(174,648)"><g class="f-spark"><use href="#st" fill="#34d399" transform="scale(.58)"/></g></g>')
            top_y = round(626 - 86 * bs, 1)

        return "".join(parts), top_y

    def build_chatcol_svg(self, aid, size="small", fight="lively", quotes=True):
        meta = self.scenes_by_id[aid]
        cfg = SIZE_PRESETS.get(size, SIZE_PRESETS["small"])
        tw_b64 = self._read_b64(f"{aid}.webp")
        tw_w, tw_h = fit_dim(meta["twinsSize"], cfg["tw_w"], cfg["tw_h"])
        rx = cfg["rx"]
        # Anchor waist-up poses snug onto top rim of input box; full-body sitters dip boots slightly over top rim
        tw_cy = 696 if meta["waistUp"] else 710

        boys_svg, boys_top_y = self._build_boys_arena(meta["fightMode"], cfg["boy_scale"], fight)

        twins_svg = (
            f'<ellipse cx="{rx}" cy="{round(tw_cy - tw_h * 0.45, 1)}" rx="{round(tw_w * 0.62, 1)}" ry="{round(tw_h * 0.52, 1)}" fill="url(#auraTwinR)"/>'
            f'<g transform="translate({rx},{tw_cy})">'
            f'<g class="tw-calm"><image x="{round(-tw_w/2,1)}" y="{round(-tw_h,1)}" width="{tw_w}" height="{tw_h}" href="data:image/webp;base64,{tw_b64}"/></g>'
            "</g>"
        )

        q_svg = ""
        qpair = ASSIST_QUOTES.get(aid)
        if quotes and qpair:
            lq, rq = qpair
            if lq:
                q_svg += render_quote_pill(lq[0], lq[1], 124, boys_top_y, "left")
            if rq:
                q_svg += render_quote_pill(rq[0], rq[1], rx, tw_cy - tw_h, "right")

        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"{ASSIST_DEFS}<style>{ASSIST_CSS}</style>"
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 864 800" preserveAspectRatio="xMidYMax meet">'
            '<rect x="1.5" y="0" width="1.2" height="800" fill="url(#eBoyL)"/>'
            '<rect x="861.3" y="0" width="1.2" height="800" fill="url(#eTwinR)"/>'
            f"{boys_svg}{twins_svg}{q_svg}</svg></svg>"
        )

    def build_home_svg(self, aid):
        meta = self.scenes_by_id[aid]
        tw_b64 = self._read_b64(f"{aid}.webp")
        tw_w, tw_h = fit_dim(meta["twinsSize"], 240.0, 210.0)
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"{ASSIST_DEFS}<style>{ASSIST_CSS}</style>"
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1100 620" preserveAspectRatio="xMidYMin meet">'
            '<ellipse cx="320" cy="170" rx="260" ry="140" fill="url(#auraBoyL)"/>'
            '<ellipse cx="760" cy="170" rx="260" ry="140" fill="url(#auraTwinR)"/>'
            f'<g transform="translate(550,272)"><g class="tw-calm">'
            f'<image x="{round(-tw_w/2,1)}" y="{round(-tw_h,1)}" width="{tw_w}" height="{tw_h}" href="data:image/webp;base64,{tw_b64}"/>'
            "</g></g></svg></svg>"
        )

    def render_live_svgs(self, static_default=False):
        with self.lock:
            chat_svg = self.build_chatcol_svg(
                self.state["chatScene"],
                self.state["size"],
                self.state["fight"],
                self.state["quotes"],
            )
            home_svg = self.build_home_svg(self.state["homeScene"])
            if static_default:
                self._atomic_write_svg("live-chatcol.svg", chat_svg)
                self._atomic_write_svg("live-home.svg", home_svg)
                self._atomic_write_theme_json("assets/assistant/live-home.svg", "assets/assistant/live-chatcol.svg")
            else:
                rev = max(0, int(self.state.get("rev", 0))) + 1
                self.state["rev"] = rev
                self._save_state()
                os.makedirs(self.live_dir, exist_ok=True)
                chat_rel = f"live/chatcol-{rev}.svg"
                home_rel = f"live/home-{rev}.svg"
                self._atomic_write_svg(chat_rel, chat_svg)
                self._atomic_write_svg(home_rel, home_svg)
                self._atomic_write_theme_json(f"assets/assistant/{home_rel}", f"assets/assistant/{chat_rel}")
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
                    "thumb": self.thumb_b64[s["id"]],
                }
                for s in self.scenes
            ]
            return {
                "chatScene": self.state["chatScene"],
                "homeScene": self.state["homeScene"],
                "filter": self.state["filter"],
                "fight": self.state["fight"],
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
            choices = [aid for aid in pool if aid != cur] or pool
            new_chat = random.choice(choices)
            home_choices = [aid for aid in pool if aid != new_chat] or pool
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

    def set_config(self, filter_val=None, fight=None, size=None, quotes=None, interval_minutes=None):
        with self.lock:
            if filter_val in ("all", "brawl", "breakup"):
                self.state["filter"] = filter_val
                pool = self._pool()
                if self.state["chatScene"] not in pool:
                    self.state["chatScene"] = pool[0]
                if self.state["homeScene"] not in pool:
                    self.state["homeScene"] = pool[1 % len(pool)]
            if fight in ("chill", "lively", "chaos"):
                self.state["fight"] = fight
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
                    sys.stderr.write(f"Assistant timer error: {exc}\n")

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
                    "serverInfo": {"name": "pantheon-assistant", "version": "12.0.0"},
                },
            }

        if method == "notifications/initialized":
            return None

        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        if method == "tools/list":
            tools = [
                {
                    "name": "open_assistant_deck",
                    "title": "Pantheon Assistant",
                    "description": "Open the Pantheon Assistant panel: attentive Gemi & Anti right on the chat input rim while Vegeta, Illidan & Sanguinius have lively animated fights in the left background (and Anti sometimes breaks up the fight!).",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {
                        "ui": {"resourceUri": APP_URI},
                        "com.google.antigravity/ui": {
                            "entrypoints": [
                                {"type": "aux_pane", "title": "Pantheon Assistant"},
                                {"type": "global", "title": "Pantheon Assistant"},
                            ]
                        },
                    },
                },
                {
                    "name": "shuffle_assistant",
                    "title": "Shuffle Assistant Scene",
                    "description": "Randomly switch the active Pantheon Assistant scene right now.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["model", "app"]}},
                },
                {
                    "name": "get_assistant_state",
                    "title": "Get Assistant State",
                    "description": "Read current Pantheon Assistant state and thumbnails.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "set_assistant_scene",
                    "title": "Set Assistant Scene",
                    "description": "Select a specific Pantheon Assistant scene ID or step prev/next.",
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
                    "name": "set_assistant_config",
                    "title": "Configure Assistant Deck",
                    "description": "Update pool filter, boy fight intensity, size, quotes toggle, or auto-shuffle interval.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "filter": {"type": "string", "enum": ["all", "brawl", "breakup"]},
                            "fight": {"type": "string", "enum": ["chill", "lively", "chaos"]},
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
            if tname == "open_assistant_deck":
                cur = self.scenes_by_id[self.state["chatScene"]]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Pantheon Assistant ready. Active scene: #{cur['num']} {cur['title']} (fight={self.state['fight']}, size={self.state['size']})."
                    ),
                }
            if tname == "get_assistant_state":
                return {"jsonrpc": "2.0", "id": req_id, "result": self._tool_result("Assistant state loaded.")}
            if tname == "shuffle_assistant":
                nc, nh = self.shuffle_now()
                cm = self.scenes_by_id[nc]
                hm = self.scenes_by_id[nh]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Shuffled Assistant! Chat: #{cm['num']} {cm['title']} | Home: #{hm['num']} {hm['title']}"
                    ),
                }
            if tname == "set_assistant_scene":
                ns = self.set_scene(scene_id=targs.get("sceneId"), direction=targs.get("direction"))
                cm = self.scenes_by_id[ns]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(f"Active Assistant scene set to #{cm['num']} {cm['title']}"),
                }
            if tname == "set_assistant_config":
                self.set_config(
                    filter_val=targs.get("filter"),
                    fight=targs.get("fight"),
                    size=targs.get("size"),
                    quotes=targs.get("quotes"),
                    interval_minutes=targs.get("intervalMinutes"),
                )
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Updated Assistant config: filter={self.state['filter']}, fight={self.state['fight']}, size={self.state['size']}, quotes={self.state['quotes']}, timer={self.state['intervalMinutes']}m"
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
                            "name": "Pantheon Assistant Deck",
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

    srv = AssistantDeckServer(args.plugin_root, args.data_dir, static_default=args.render_once)
    if args.render_once:
        sys.stderr.write("Rendered Assistant live-chatcol.svg, live-home.svg, and themes/pantheon-assistant.json\n")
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
            sys.stderr.write(f"Assistant RPC error: {exc}\n")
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
