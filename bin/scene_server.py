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

APP_URI = "ui://vegeta-scenes/deck.html"
PROTOCOL_VERSION = "2024-11-05"

SHARED_DEFS = (
    "<defs>"
    '<radialGradient id="auraP" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#a855f7" stop-opacity="0.16"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="auraB" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0.15"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="beamP" x1="1" y1="0" x2="0" y2="0">'
    '<stop offset="0%" stop-color="#f5d0fe"/>'
    '<stop offset="55%" stop-color="#a855f7" stop-opacity="0.8"/>'
    '<stop offset="100%" stop-color="#a855f7" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="beamB" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0%" stop-color="#e0f2fe"/>'
    '<stop offset="55%" stop-color="#38bdf8" stop-opacity="0.8"/>'
    '<stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="eV" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#a855f7" stop-opacity="0"/>'
    '<stop offset="68%" stop-color="#a855f7" stop-opacity="0.16"/>'
    '<stop offset="100%" stop-color="#a855f7" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="eG" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0"/>'
    '<stop offset="68%" stop-color="#38bdf8" stop-opacity="0.15"/>'
    '<stop offset="100%" stop-color="#2563eb" stop-opacity="0"/></linearGradient>'
    '<g id="st"><path d="M0-9C1-2 2-1 9 0C2 1 1 2 0 9C-1 2-2 1-9 0C-2-1-1-2 0-9Z"/></g>'
    "</defs>"
)

SHARED_CSS = (
    ".m-float{animation:mFloat 3.6s ease-in-out infinite}"
    ".m-breath{animation:mBreath 3.2s ease-in-out infinite}"
    ".m-cozy{animation:mCozy 4s ease-in-out infinite}"
    ".m-bounce{animation:mBounce 1.9s ease-in-out infinite}"
    ".m-pop{animation:mPop 2.6s ease-in-out infinite}"
    ".m-hammock{animation:mHammock 4.6s ease-in-out infinite}"
    ".m-hop{animation:mHop 2.1s ease-in-out infinite}"
    ".m-dash{animation:mDash 2.2s ease-in-out infinite}"
    ".m-shake{animation:mShake 1.4s ease-in-out infinite}"
    ".m-glide{animation:mGlide 3s ease-in-out infinite}"
    ".alt-delay{animation-delay:-1.3s}"
    ".fx-p{animation:fxP 2.2s ease-in-out infinite}"
    ".fx-p2{animation:fxP 1.6s ease-in-out .6s infinite}"
    ".fx-rise{animation:fxRise 3.2s ease-out infinite}"
    ".fx-rise2{animation:fxRise 3.2s ease-out 1.4s infinite}"
    ".fx-fall{animation:fxFall 2.8s linear infinite}"
    ".fx-fall2{animation:fxFall 2.8s linear 1.2s infinite}"
    ".fx-spin{animation:fxSpin 9s linear infinite}"
    ".fx-ring{animation:fxRing 2.1s ease-out infinite}"
    ".fx-ring2{animation:fxRing 2.1s ease-out 1s infinite}"
    ".fx-zap{animation:fxZap 1.1s steps(2,end) infinite}"
    ".fx-diag{animation:fxDiag 2.4s linear infinite}"
    ".fx-diag2{animation:fxDiag 2.4s linear 1.1s infinite}"
    ".fx-tw{animation:fxTw 3.4s ease-in-out infinite}"
    ".fx-tw2{animation:fxTw 4.1s ease-in-out 1.2s infinite}"
    ".fx-tw3{animation:fxTw 2.9s ease-in-out 2s infinite}"
    ".q-l{animation:qFloat 5.2s ease-in-out infinite}"
    ".q-r{animation:qFloat 5.2s ease-in-out -2.6s infinite}"
    ".q-c{animation:qFloat 5.2s ease-in-out infinite}"
    "@keyframes mFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}"
    "@keyframes mBreath{0%,100%{transform:scaleY(1) translateY(0)}50%{transform:scaleY(1.018) translateY(-2px)}}"
    "@keyframes mCozy{0%,100%{transform:rotate(-.8deg) translateY(0)}50%{transform:rotate(.8deg) translateY(-3px)}}"
    "@keyframes mBounce{0%,100%{transform:translateY(0)}45%{transform:translateY(-7px)}60%{transform:translateY(0)}80%{transform:translateY(-3px)}}"
    "@keyframes mPop{0%,100%{transform:scale(1)}50%{transform:scale(1.028)}}"
    "@keyframes mHammock{0%,100%{transform:rotate(-1.6deg) translateY(0)}50%{transform:rotate(1.6deg) translateY(-4px)}}"
    "@keyframes mHop{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-5px) rotate(.9deg)}}"
    "@keyframes mDash{0%,100%{transform:translateX(-2px)}50%{transform:translateX(3px) translateY(-3px)}}"
    "@keyframes mShake{0%,100%{transform:translate(0,0)}25%{transform:translate(-1.5px,-1px)}50%{transform:translate(1.5px,0)}75%{transform:translate(-1px,1px)}}"
    "@keyframes mGlide{0%,100%{transform:translate(-3px,-2px)}50%{transform:translate(3px,-6px)}}"
    "@keyframes fxP{0%,100%{opacity:.28;transform:scale(.92)}50%{opacity:.95;transform:scale(1.12)}}"
    "@keyframes fxRise{0%{opacity:0;transform:translateY(6px) scale(.85)}30%{opacity:.85}100%{opacity:0;transform:translateY(-28px) scale(1.1)}}"
    "@keyframes fxFall{0%{opacity:0;transform:translateY(-16px)}20%{opacity:.95}100%{opacity:0;transform:translateY(42px)}}"
    "@keyframes fxSpin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}"
    "@keyframes fxRing{0%{opacity:.8;transform:scale(.45)}100%{opacity:0;transform:scale(1.65)}}"
    "@keyframes fxZap{0%,45%,100%{opacity:.2}50%,85%{opacity:1}}"
    "@keyframes fxDiag{0%{opacity:0;transform:translate(16px,-16px)}20%{opacity:.95}100%{opacity:0;transform:translate(-34px,34px)}}"
    "@keyframes fxTw{0%,100%{opacity:.18}50%{opacity:.78}}"
    "@keyframes qFloat{0%,100%{opacity:.8;transform:translateY(0)}50%{opacity:.97;transform:translateY(-2.5px)}}"
    "@media(prefers-reduced-motion:reduce){"
    ".m-float,.m-breath,.m-cozy,.m-bounce,.m-pop,.m-hammock,.m-hop,.m-dash,.m-shake,.m-glide,"
    ".fx-p,.fx-p2,.fx-rise,.fx-rise2,.fx-fall,.fx-fall2,.fx-spin,.fx-ring,.fx-ring2,.fx-zap,"
    ".fx-diag,.fx-diag2,.fx-tw,.fx-tw2,.fx-tw3,.q-l,.q-r,.q-c{animation:none}}"
)


def center_fx(sid):
    table = {
        "s11": '<g transform="translate(0,-92)"><g class="fx-ring"><ellipse rx="68" ry="20" fill="none" stroke="#c084fc" stroke-width="1.6" opacity=".6"/></g></g><g transform="translate(-76,-195)"><g class="fx-rise"><use href="#st" fill="#e9d5ff" transform="scale(.55)"/></g></g><g transform="translate(78,-205)"><g class="fx-rise2"><use href="#st" fill="#7dd3fc" transform="scale(.5)"/></g></g>',
        "s12": '<g transform="translate(0,-54)"><g class="fx-p"><rect x="-56" y="-2" width="112" height="3" rx="1.5" fill="url(#beamB)" opacity=".55"/></g></g><g transform="translate(-62,-225)"><g class="fx-p"><use href="#st" fill="#c084fc" transform="scale(.55)"/></g></g><g transform="translate(64,-232)"><g class="fx-p2"><use href="#st" fill="#bae6fd" transform="scale(.6)"/></g></g>',
        "s13": '<g transform="translate(-32,-125)"><g class="fx-rise"><path d="M0 0C-4-8 4-14 0-22" fill="none" stroke="#f8fafc" stroke-width="2" stroke-linecap="round" opacity=".65"/></g></g><g transform="translate(-20,-122)"><g class="fx-rise2"><path d="M0 0C4-8-4-14 0-22" fill="none" stroke="#e9d5ff" stroke-width="1.8" stroke-linecap="round" opacity=".65"/></g></g><g transform="translate(46,-178)"><g class="fx-p"><use href="#st" fill="#fde68a" transform="scale(.5)"/></g></g>',
        "s14": '<g transform="translate(8,-122)"><g class="fx-zap"><path d="M-28-20Q0-4 28 24" fill="none" stroke="#7dd3fc" stroke-width="3" stroke-linecap="round"/><use href="#st" fill="#ffffff" transform="scale(.95)"/></g></g><g transform="translate(-52,-160)"><g class="fx-zap"><circle r="4" fill="#fb7185"/></g></g><g transform="translate(56,-152)"><g class="fx-p2"><use href="#st" fill="#f0abfc" transform="scale(.65)"/></g></g>',
        "s15": '<g transform="translate(0,-138)"><g class="fx-ring"><circle r="22" fill="none" stroke="#fde047" stroke-width="2.2"/></g><g class="fx-p"><use href="#st" fill="#ffffff" transform="scale(1.25)"/></g></g><g transform="translate(-28,-172)"><g class="fx-rise"><use href="#st" fill="#d8b4fe" transform="scale(.6)"/></g></g><g transform="translate(28,-176)"><g class="fx-rise2"><use href="#st" fill="#7dd3fc" transform="scale(.6)"/></g></g>',
        "s16": '<g transform="translate(58,-182)"><g class="fx-rise"><text font-family="sans-serif" font-weight="700" font-size="16" fill="#d8b4fe">Z</text></g></g><g transform="translate(76,-198)"><g class="fx-rise2"><text font-family="sans-serif" font-weight="700" font-size="12" fill="#93c5fd">z</text></g></g><g transform="translate(-70,-212)"><g class="fx-p"><use href="#st" fill="#dbeafe" transform="scale(.55)"/></g></g>',
        "s17": '<g transform="translate(66,-222)"><g class="fx-zap"><path d="M-7-2L-2-2L-2-7M7-2L2-2L2-7M-7 4L-2 4L-2 9M7 4L2 4L2 9" fill="none" stroke="#f43f5e" stroke-width="2.2" stroke-linecap="round"/></g></g><g transform="translate(-52,-215)"><g class="fx-p"><use href="#st" fill="#7dd3fc" transform="scale(.7)"/></g></g>',
        "s18": '<g transform="translate(-74,-226)"><g class="fx-fall"><use href="#st" fill="#fde047" transform="scale(.65)"/></g></g><g transform="translate(0,-240)"><g class="fx-fall2"><use href="#st" fill="#c084fc" transform="scale(.7)"/></g></g><g transform="translate(72,-220)"><g class="fx-fall"><use href="#st" fill="#7dd3fc" transform="scale(.65)"/></g></g>',
        "s19": '<g transform="translate(-48,-154)"><g class="fx-p"><rect x="-24" y="-2" width="48" height="2" rx="1" fill="#7dd3fc"/></g></g><g transform="translate(18,-214)"><g class="fx-zap"><circle r="14" fill="none" stroke="#e879f9" stroke-width="1.8"/></g></g><g transform="translate(52,-180)"><g class="fx-rise"><use href="#st" fill="#c4b5fd" transform="scale(.45)"/></g></g>',
        "s20": '<g transform="translate(68,-64)"><g class="fx-rise"><use href="#st" fill="#e879f9" transform="scale(.55)"/></g></g><g transform="translate(-14,-158)"><g class="fx-rise2"><use href="#st" fill="#7dd3fc" transform="scale(.55)"/></g></g><g transform="translate(0,-196)"><g class="fx-p"><use href="#st" fill="#dbeafe" transform="scale(.5)"/></g></g>',
        "s01": '<g transform="translate(-60,-150)"><g class="fx-zap"><rect x="-48" y="-1" width="42" height="2" rx="1" fill="#d8b4fe"/></g></g><g transform="translate(68,-112)"><g class="fx-zap"><rect x="-20" y="-1" width="48" height="2" rx="1" fill="#7dd3fc"/></g></g><g transform="translate(0,-128)"><g class="fx-p"><use href="#st" fill="#ffffff" transform="scale(.85)"/></g></g>',
        "s02": '<g transform="translate(4,-142)"><g class="fx-ring"><circle r="18" fill="none" stroke="#ffffff" stroke-width="2"/></g><g class="fx-zap"><use href="#st" fill="#fde047" transform="scale(1.15)"/></g></g><g transform="translate(18,-168)"><g class="fx-rise"><use href="#st" fill="#e879f9" transform="scale(.5)"/></g></g>',
        "s03": '<g transform="translate(52,-128)"><g class="fx-ring"><circle r="30" fill="none" stroke="#c084fc" stroke-width="2.4"/></g><g class="fx-ring2"><circle r="22" fill="none" stroke="#e9d5ff" stroke-width="1.6"/></g></g><g transform="translate(-44,-186)"><g class="fx-p"><use href="#st" fill="#bae6fd" transform="scale(.6)"/></g></g>',
        "s04": '<g transform="translate(-74,-146)"><g class="fx-p"><rect x="-48" y="-5" width="60" height="10" rx="5" fill="url(#beamP)"/></g></g><g transform="translate(74,-146)"><g class="fx-p2"><rect x="-12" y="-5" width="60" height="10" rx="5" fill="url(#beamB)"/></g></g><g transform="translate(0,-212)"><g class="fx-tw"><use href="#st" fill="#ffffff" transform="scale(.7)"/></g></g>',
        "s05": '<g transform="translate(-28,-222)"><g class="fx-diag"><use href="#st" fill="#e0f2fe" transform="scale(.6)"/></g></g><g transform="translate(54,-226)"><g class="fx-diag2"><use href="#st" fill="#7dd3fc" transform="scale(.7)"/></g></g><g transform="translate(88,-182)"><g class="fx-diag"><use href="#st" fill="#bae6fd" transform="scale(.55)"/></g></g>',
        "s06": '<g transform="translate(-74,-82)"><g class="fx-rise"><rect x="-4" y="-4" width="8" height="7" rx="2" fill="#9333ea" transform="rotate(24)"/></g></g><g transform="translate(-22,-48)"><g class="fx-rise2"><rect x="-3" y="-3" width="6" height="6" rx="1" fill="#d8b4fe" transform="rotate(-18)"/></g></g><g transform="translate(-48,-178)"><g class="fx-p"><use href="#st" fill="#f0abfc" transform="scale(.7)"/></g></g>',
        "s07": '<g transform="translate(0,-136)"><g class="fx-spin"><g transform="translate(76,0)"><use href="#st" fill="#7dd3fc" transform="scale(.55)"/></g><g transform="translate(-76,0)"><use href="#st" fill="#e0f2fe" transform="scale(.5)"/></g></g></g><g transform="translate(0,-212)"><g class="fx-p"><use href="#st" fill="#c084fc" transform="scale(.6)"/></g></g>',
        "s08": '<g transform="translate(12,-148)"><g class="fx-ring"><circle r="16" fill="none" stroke="#c084fc" stroke-width="2"/></g><g class="fx-p"><use href="#st" fill="#7dd3fc" transform="scale(.9)"/></g></g>',
        "s09": '<g transform="translate(66,-162)"><g class="fx-p"><circle r="16" fill="none" stroke="#e879f9" stroke-width="2"/></g><g class="fx-p2"><use href="#st" fill="#f5d0fe" transform="scale(.8)"/></g></g><g transform="translate(-42,-206)"><g class="fx-zap"><use href="#st" fill="#e0f2fe" transform="scale(.7)"/></g></g>',
        "s10": '<g transform="translate(-42,-176)"><g class="fx-spin"><circle r="54" fill="none" stroke="#7dd3fc" stroke-width="1.2" stroke-dasharray="10 8" opacity=".6"/></g></g><g transform="translate(8,-132)"><g class="fx-ring"><circle r="20" fill="none" stroke="#f0abfc" stroke-width="2"/></g><g class="fx-p"><use href="#st" fill="#ffffff" transform="scale(1.05)"/></g></g>',
    }
    return table.get(sid, "")


def split_fx(sid):
    left_fx = '<g transform="translate(-38,-182)"><g class="fx-p"><use href="#st" fill="#7dd3fc" transform="scale(.5)"/></g></g>'
    right_fx = '<g transform="translate(38,-182)"><g class="fx-p2"><use href="#st" fill="#d8b4fe" transform="scale(.5)"/></g></g>'
    if sid == "s13":
        left_fx = '<g transform="translate(-8,-112)"><g class="fx-rise"><path d="M0 0C-4-8 4-14 0-22" fill="none" stroke="#f8fafc" stroke-width="2" stroke-linecap="round" opacity=".65"/></g></g>'
        right_fx = '<g transform="translate(26,-162)"><g class="fx-p"><use href="#st" fill="#fde68a" transform="scale(.5)"/></g></g>'
    elif sid == "s16":
        left_fx = '<g transform="translate(48,-168)"><g class="fx-rise"><text font-family="sans-serif" font-weight="700" font-size="14" fill="#93c5fd">z</text></g></g>'
        right_fx = '<g transform="translate(34,-176)"><g class="fx-rise2"><text font-family="sans-serif" font-weight="700" font-size="14" fill="#d8b4fe">Z</text></g></g>'
    elif sid == "s17":
        right_fx = '<g transform="translate(24,-186)"><g class="fx-zap"><path d="M-6-2L-2-2L-2-6M6-2L2-2L2-6M-6 4L-2 4L-2 8M6 4L2 4L2 8" fill="none" stroke="#f43f5e" stroke-width="2" stroke-linecap="round"/></g></g>'
    elif sid == "s18":
        left_fx = '<g transform="translate(-40,-206)"><g class="fx-fall"><use href="#st" fill="#fde047" transform="scale(.6)"/></g></g>'
        right_fx = '<g transform="translate(34,-206)"><g class="fx-fall2"><use href="#st" fill="#c084fc" transform="scale(.6)"/></g></g>'
    elif sid == "s11":
        right_fx = '<g transform="translate(0,-84)"><g class="fx-ring"><ellipse rx="46" ry="15" fill="none" stroke="#c084fc" stroke-width="1.4" opacity=".6"/></g></g>'
    elif sid == "s14":
        left_fx = '<g transform="translate(28,-102)"><g class="fx-zap"><use href="#st" fill="#7dd3fc" transform="scale(.75)"/></g></g>'
        right_fx = '<g transform="translate(-26,-126)"><g class="fx-p2"><use href="#st" fill="#f0abfc" transform="scale(.65)"/></g></g>'
    elif sid == "s19":
        left_fx = '<g transform="translate(24,-130)"><g class="fx-p"><rect x="-22" y="-1.5" width="44" height="2" rx="1" fill="#7dd3fc"/></g></g>'
        right_fx = '<g transform="translate(-24,-176)"><g class="fx-zap"><circle r="11" fill="none" stroke="#e879f9" stroke-width="1.6"/></g></g>'
    elif sid == "s20":
        left_fx = '<g transform="translate(34,-120)"><g class="fx-rise"><use href="#st" fill="#7dd3fc" transform="scale(.55)"/></g></g>'
        right_fx = '<g transform="translate(-26,-56)"><g class="fx-rise2"><use href="#st" fill="#e879f9" transform="scale(.55)"/></g></g>'
    elif sid == "s12":
        left_fx = '<g transform="translate(0,-2)"><g class="fx-p"><rect x="-42" y="-1" width="84" height="2" rx="1" fill="url(#beamP)" opacity=".5"/></g></g>'
        right_fx = '<g transform="translate(0,-2)"><g class="fx-p2"><rect x="-42" y="-1" width="84" height="2" rx="1" fill="url(#beamB)" opacity=".5"/></g></g>'
    return left_fx, right_fx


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

SCENE_QUOTES = {
    "s11": (("Standing by to assist!", "#7dd3fc"), ("Tch... don't slow me down.", "#c084fc")),
    "s12": (("Watching every keystroke!", "#7dd3fc"), ("Make this code worthy.", "#c084fc")),
    "s13": (("Boba break approved!", "#7dd3fc"), ("Ramen fuels Ultra Ego.", "#c084fc")),
    "s14": (("Squashing bugs cleanly!", "#7dd3fc"), ("I'll Hakai the whole stack!", "#c084fc")),
    "s15": (("Teamwork makes it ship!", "#7dd3fc"), ("Hmph... not bad.", "#c084fc")),
    "s16": (("Zzz... recharging tokens...", "#7dd3fc"), ("Resting is for mortals... Zzz.", "#c084fc")),
    "s17": (("Careful with that edge case!", "#7dd3fc"), ("Quiet! I see the bug!", "#c084fc")),
    "s18": (("Tests green! Ship it!", "#7dd3fc"), ("Expected nothing less!", "#c084fc")),
    "s19": (("Diff looks clean!", "#7dd3fc"), ("Refactor that immediately.", "#c084fc")),
    "s20": (("Cozy coding vibes!", "#7dd3fc"), ("Keep moving forward.", "#c084fc")),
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


class SceneDeckServer:
    def __init__(self, plugin_root, data_dir, static_default=False):
        self.plugin_root = os.path.abspath(plugin_root)
        self.assets_dir = os.path.join(self.plugin_root, "assets")
        self.live_dir = os.path.join(self.assets_dir, "live")
        self.scenes_dir = os.path.join(self.assets_dir, "scenes")
        self.thumbs_dir = os.path.join(self.scenes_dir, "thumbs")
        self.data_dir = os.path.abspath(data_dir)
        self.state_path = os.path.join(self.data_dir, "state.json")
        self.html_path = os.path.join(self.plugin_root, "app", "scene-deck.html")
        self.theme_touch_path = os.path.join(self.plugin_root, "themes", "vegeta-ultra-ego.json")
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
        if static_default or not self._theme_files_ready():
            self.render_live_svgs(static_default=static_default)

    def _default_state(self):
        return {
            "chatScene": "s12",
            "homeScene": "s18",
            "filter": "all",
            "layout": "split",
            "size": "small",
            "quotes": False,
            "intervalMinutes": 0,
            "lastShuffleTs": time.time(),
            "rev": 0,
            "stateVersion": 21,
        }

    def _theme_files_ready(self):
        if not os.path.exists(self.theme_touch_path):
            return False
        try:
            with open(self.theme_touch_path, "r", encoding="utf-8") as f:
                obj = json.load(f)
            wps = obj.get("wallpapers") or {}
            if not wps:
                return False
            for cfg in wps.values():
                src = cfg.get("src") if isinstance(cfg, dict) else ""
                if not src or not os.path.isfile(os.path.join(self.plugin_root, src)):
                    return False
            return True
        except Exception:
            return False

    def _load_state(self):
        st = self._default_state()
        migrated = False
        if os.path.exists(self.state_path):
            try:
                with open(self.state_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    old_ver = int(loaded.get("stateVersion", 0) or 0)
                    st.update(loaded)
                    if old_ver < 21:
                        st["intervalMinutes"] = 0
                        st["stateVersion"] = 21
                        migrated = True
            except Exception as exc:
                sys.stderr.write(f"Failed to load state.json: {exc}\n")
        if st.get("chatScene") not in self.scenes_by_id:
            st["chatScene"] = "s12"
        if st.get("homeScene") not in self.scenes_by_id:
            st["homeScene"] = "s18"
        if st.get("filter") not in ("all", "companions", "combat"):
            st["filter"] = "all"
        if st.get("layout") not in ("split", "center"):
            st["layout"] = "split"
        if st.get("size") not in SIZE_PRESETS:
            st["size"] = "small"
        st["quotes"] = bool(st.get("quotes", False))
        try:
            st["intervalMinutes"] = int(st.get("intervalMinutes", 0))
        except Exception:
            st["intervalMinutes"] = 0
        if st["intervalMinutes"] not in (0, 5, 15, 30):
            st["intervalMinutes"] = 0
        if not isinstance(st.get("lastShuffleTs"), (int, float)):
            st["lastShuffleTs"] = time.time()
        try:
            st["rev"] = max(0, int(st.get("rev", 0)))
        except Exception:
            st["rev"] = 0
        if migrated:
            self.state = st
            self._save_state()
        return st

    def _save_state(self):
        tmp = self.state_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)
        os.replace(tmp, self.state_path)

    def _pool(self):
        flt = self.state["filter"]
        if flt == "companions":
            return [s["id"] for s in self.scenes if s["category"] == "companion"]
        if flt == "combat":
            return [s["id"] for s in self.scenes if s["category"] == "combat"]
        return [s["id"] for s in self.scenes]

    def _read_b64(self, filename):
        with open(os.path.join(self.scenes_dir, filename), "rb") as f:
            return base64.b64encode(f.read()).decode("ascii")

    def _atomic_write_svg(self, out_name, svg_text):
        data = svg_text.encode("utf-8")
        if len(data) > 524288:
            raise ValueError(f"{out_name} exceeded 512 KiB ({len(data)} bytes)")
        ET.fromstring(data)
        target = os.path.join(self.assets_dir, out_name)
        tmp = target + ".tmp"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, target)

    def build_chatcol_svg(self, sid, layout, size="small", quotes=False):
        meta = self.scenes_by_id[sid]
        cfg = SIZE_PRESETS.get(size, SIZE_PRESETS["small"])
        base_cy = 688 if meta["waistUp"] else 682
        q_svg = ""
        qpair = SCENE_QUOTES.get(sid, (("Ultra Ego unleashed!", "#c084fc"), ("Zero-G precision!", "#7dd3fc")))
        if layout == "split" and meta["splitable"]:
            lb = self._read_b64(f"{sid}_L.webp")
            rb = self._read_b64(f"{sid}_R.webp")
            lw, lh = meta["leftSize"]
            rw, rh = meta["rightSize"]
            sl = min(cfg["split_w"] / max(lw, 1), cfg["split_h"] / max(lh, 1))
            sr = min(cfg["split_w"] / max(rw, 1), cfg["split_h"] / max(rh, 1))
            dlw, dlh = round(lw * sl, 1), round(lh * sl, 1)
            drw, drh = round(rw * sr, 1), round(rh * sr, 1)
            m_class = meta["motion"]
            lfx, rfx = split_fx(sid)
            lx, rx = cfg["lx"], cfg["rx"]
            arx, ary = cfg["aura_rx"], cfg["aura_ry"]
            fxs = cfg["split_fx"]
            aura_cy = round(base_cy - max(dlh, drh) * 0.45, 1)
            if quotes and qpair:
                lq, rq = qpair
                if lq:
                    q_svg += render_quote_pill(lq[0], lq[1], lx, base_cy - dlh, "left")
                if rq:
                    q_svg += render_quote_pill(rq[0], rq[1], rx, base_cy - drh, "right")
            body = (
                f'<ellipse cx="{lx}" cy="{aura_cy}" rx="{arx}" ry="{ary}" fill="url(#auraP)"/>'
                f'<ellipse cx="{rx}" cy="{aura_cy}" rx="{arx}" ry="{ary}" fill="url(#auraB)"/>'
                f'<g transform="translate({lx},{base_cy})">'
                f'<g class="{m_class}"><image x="{round(-dlw/2,1)}" y="{round(-dlh,1)}" width="{dlw}" height="{dlh}" href="data:image/webp;base64,{lb}"/></g>'
                f'<g transform="scale({fxs})">{lfx}</g></g>'
                f'<g transform="translate({rx},{base_cy})">'
                f'<g class="{m_class} alt-delay"><image x="{round(-drw/2,1)}" y="{round(-drh,1)}" width="{drw}" height="{drh}" href="data:image/webp;base64,{rb}"/></g>'
                f'<g transform="scale({fxs})">{rfx}</g></g>'
                f"{q_svg}"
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
                f'<ellipse cx="432" cy="{aura_cy}" rx="{aura_rx}" ry="{aura_ry}" fill="url(#auraP)"/>'
                f'<ellipse cx="432" cy="{aura_cy}" rx="{aura_rx}" ry="{aura_ry}" fill="url(#auraB)"/>'
                f'<g transform="translate(432,{scene_cy})">'
                f'<g class="{meta["motion"]}"><image x="{-half}" y="{-cbox}" width="{cbox}" height="{cbox}" preserveAspectRatio="xMidYMax meet" href="data:image/webp;base64,{cb}"/></g>'
                f'<g transform="scale({fxs})">{center_fx(sid)}</g></g>'
                f"{q_svg}"
            )

        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"{SHARED_DEFS}<style>{SHARED_CSS}</style>"
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 864 800" preserveAspectRatio="xMidYMax meet">'
            '<rect x="1.5" y="0" width="1.2" height="800" fill="url(#eV)"/>'
            '<rect x="861.3" y="0" width="1.2" height="800" fill="url(#eG)"/>'
            f"{body}</svg></svg>"
        )

    def build_home_svg(self, sid):
        meta = self.scenes_by_id[sid]
        hb = self._read_b64(f"{sid}.webp")
        star_pts = [
            (92, 46, "fx-tw", 0.34), (218, 38, "fx-tw2", 0.25), (366, 60, "fx-tw3", 0.32),
            (736, 52, "fx-tw", 0.32), (886, 40, "fx-tw2", 0.26), (1008, 56, "fx-tw3", 0.34),
            (292, 134, "fx-tw2", 0.22), (812, 128, "fx-tw", 0.24), (144, 178, "fx-tw3", 0.2),
            (964, 170, "fx-tw2", 0.22),
        ]
        stars = "".join(
            f'<g transform="translate({sx},{sy})"><use class="{cl}" href="#st" fill="#dbeafe" transform="scale({sc})"/></g>'
            for sx, sy, cl, sc in star_pts
        )
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"{SHARED_DEFS}<style>{SHARED_CSS}</style>"
            '<rect width="100%" height="100%" fill="url(#auraP)"/>'
            '<rect width="100%" height="100%" fill="url(#auraB)"/>'
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1100 620" preserveAspectRatio="xMidYMin meet">'
            f"{stars}"
            '<g transform="translate(550,276)">'
            f'<g class="{meta["motion"]}"><image x="-110" y="-220" width="220" height="220" preserveAspectRatio="xMidYMax meet" href="data:image/webp;base64,{hb}"/></g>'
            f'<g transform="scale(0.83)">{center_fx(sid)}</g></g></svg></svg>'
        )

    def _atomic_write_theme_json(self, home_src, chatcol_src):
        theme_obj = {
            "id": "vegeta-ultra-ego",
            "label": "Ultra Ego Vegeta",
            "mode": "dark",
            "seeds": {
                "homeGlow": "#a855f72e",
            },
            "wallpapers": {
                "home": {
                    "src": home_src,
                    "rendering": "auto",
                    "opacity": 1,
                },
                "chat": {
                    "src": "assets/chat-backdrop.svg",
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
        os.makedirs(os.path.dirname(self.theme_touch_path), exist_ok=True)
        tmp = self.theme_touch_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(theme_obj, f, indent=2)
            f.write("\n")
        os.replace(tmp, self.theme_touch_path)

    def _prune_live_svgs(self, keep_rev=None):
        if not os.path.isdir(self.live_dir):
            return
        for prefix in ("chatcol-", "home-"):
            entries = []
            for name in os.listdir(self.live_dir):
                if name.startswith(prefix) and name.endswith(".svg"):
                    rev_str = name[len(prefix) : -4]
                    if rev_str.isdigit():
                        path = os.path.join(self.live_dir, name)
                        try:
                            mt = os.path.getmtime(path)
                        except OSError:
                            continue
                        entries.append((mt, int(rev_str), path))
            entries.sort(key=lambda item: (item[0], item[1]), reverse=True)
            for _, rnum, path in entries[2:]:
                if keep_rev is not None and rnum == keep_rev:
                    continue
                try:
                    os.remove(path)
                except Exception as exc:
                    sys.stderr.write(f"Could not prune {path}: {exc}\n")

    def render_live_svgs(self, static_default=False):
        with self.lock:
            chat_svg = self.build_chatcol_svg(self.state["chatScene"], self.state["layout"], self.state["size"], self.state["quotes"])
            home_svg = self.build_home_svg(self.state["homeScene"])
            if static_default:
                self._atomic_write_svg("live-chatcol.svg", chat_svg)
                self._atomic_write_svg("live-home.svg", home_svg)
                self._atomic_write_theme_json("assets/live-home.svg", "assets/live-chatcol.svg")
            else:
                rev = max(max(0, int(self.state.get("rev", 0))) + 1, int(time.time() * 1000))
                self.state["rev"] = rev
                self._save_state()
                os.makedirs(self.live_dir, exist_ok=True)
                chat_rel = f"live/chatcol-{rev}.svg"
                home_rel = f"live/home-{rev}.svg"
                self._atomic_write_svg(chat_rel, chat_svg)
                self._atomic_write_svg(home_rel, home_svg)
                self._atomic_write_theme_json(f"assets/{home_rel}", f"assets/{chat_rel}")
                self._prune_live_svgs(keep_rev=rev)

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
                if cur in pool:
                    idx = pool.index(cur)
                else:
                    idx = 0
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
            if filter_val in ("all", "companions", "combat"):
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
                    sys.stderr.write(f"Timer error: {exc}\n")

        t = threading.Thread(target=loop, daemon=True)
        t.start()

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
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {
                        "tools": {},
                        "resources": {},
                    },
                    "serverInfo": {
                        "name": "vegeta-ultra-ego-scenes",
                        "version": "10.0.0",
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
                    "name": "open_scene_deck",
                    "title": "Vegeta & Gemini",
                    "description": "Open the Vegeta & Gemini Scene Deck to shuffle scenes, pick any of the 20 scenes, toggle Left & Right Split vs Center layout, and control the auto-shuffle timer.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {
                        "ui": {"resourceUri": APP_URI},
                        "com.google.antigravity/ui": {
                            "entrypoints": [
                                {"type": "aux_pane", "title": "Vegeta & Gemini"},
                                {"type": "global", "title": "Vegeta & Gemini"},
                            ]
                        },
                    },
                },
                {
                    "name": "shuffle_scene",
                    "title": "Shuffle Scene",
                    "description": "Randomly switch the active Vegeta & Gemini wallpaper scene right now.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["model", "app"]}},
                },
                {
                    "name": "get_state",
                    "title": "Get Deck State",
                    "description": "Read current scene deck state and thumbnails.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "set_scene",
                    "title": "Set Scene",
                    "description": "Select a specific scene ID or step prev/next.",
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
                    "name": "set_config",
                    "title": "Configure Scene Deck",
                    "description": "Update pool filter, companion layout, or auto-shuffle interval.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "filter": {"type": "string", "enum": ["all", "companions", "combat"]},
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
            if tname == "open_scene_deck":
                cur = self.scenes_by_id[self.state["chatScene"]]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Scene Deck ready. Current chat scene: #{cur['num']} {cur['title']} ({self.state['layout']} layout)."
                    ),
                }
            if tname == "get_state":
                return {"jsonrpc": "2.0", "id": req_id, "result": self._tool_result("State loaded.")}
            if tname == "shuffle_scene":
                nc, nh = self.shuffle_now()
                cm = self.scenes_by_id[nc]
                hm = self.scenes_by_id[nh]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Shuffled! Chat: #{cm['num']} {cm['title']} | Home: #{hm['num']} {hm['title']}"
                    ),
                }
            if tname == "set_scene":
                ns = self.set_scene(scene_id=targs.get("sceneId"), direction=targs.get("direction"))
                cm = self.scenes_by_id[ns]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(f"Active scene set to #{cm['num']} {cm['title']}"),
                }
            if tname == "set_config":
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
                        f"Updated config: filter={self.state['filter']}, layout={self.state['layout']}, size={self.state['size']}, timer={self.state['intervalMinutes']}m"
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
                            "name": "Vegeta & Gemini Scene Deck",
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

    srv = SceneDeckServer(args.plugin_root, args.data_dir, static_default=args.render_once)
    if args.render_once:
        sys.stderr.write("Rendered live-chatcol.svg and live-home.svg\n")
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
            sys.stderr.write(f"RPC error: {exc}\n")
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
