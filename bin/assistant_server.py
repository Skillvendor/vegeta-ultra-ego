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

_BIN_DIR = os.path.dirname(os.path.abspath(__file__))
if _BIN_DIR not in sys.path:
    sys.path.insert(0, _BIN_DIR)
from fight_engine import build_fight_scene
from gimi_engine import GIMI_DEFS, build_gimi_scene
from stats_engine import LiveStatsEngine

CHAT_BG_OPACITY = {
    "off": None,
    "subtle": 0.24,
    "balanced": 0.36,
    "vivid": 0.48,
}

STAGE_POSE_KEYS = (
    "gimi_coder",
    "gimi_glasses",
    "gimi_aha",
    "gimi_cheer",
    "gimi_boba",
    "gimi_wave",
    "gimi_glide",
    "gimi_magnify",
    "gimi_ribbon",
    "gimi_juggle",
    "gimi_nap",
    "gimi_stretch",
)

PET_REACTIONS = (
    "Hehe, keep coding! You got this!",
    "All checks looking green so far!",
    "Starlight boost +10!",
    "Need a boba break soon?",
    "Pat received! Mood: radiant.",
    "Watching over your diffs!",
    "Nice combo! Ready for the next step.",
    "Astral energy recharged!",
)

APP_URI = "ui://pantheon-assistant/deck.html"
DEFAULT_PROTOCOL = "2024-11-05"

BOY_KEYS = (
    "hero_sanguinius",
    "hero_illidan",
    "hero_vegeta",
    "vegeta_beam",
    "vegeta_dash",
    "vegeta_recoil",
    "illidan_slash",
    "illidan_eyebeam",
    "illidan_recoil",
    "sanguinius_dive",
    "sanguinius_guard",
    "veg_f1",
    "veg_f2",
    "veg_f3",
    "veg_f4",
    "ill_f1",
    "ill_f2",
    "ill_f3",
    "ill_f4",
    "sang_f1",
    "sang_f2",
    "sang_f3",
    "sang_f4",
)

GIMI_KEYS = (
    "gimi_coder", "gimi_aha", "gimi_glide", "gimi_shush",
    "gimi_peek", "gimi_tablet", "gimi_ribbon", "chibi_chase", "chibi_check",
    "gimi_boba", "gimi_glasses", "gimi_cheer", "gimi_wave",
    "gimi_stretch", "gimi_magnify", "gimi_juggle", "gimi_nap",
)
GIMI_VALID_MODES = (
    "auto",
    "coder_life",
    "roam_tour",
    "chibi_squad",
    "boba_juggle",
    "ribbon_referee",
    "ribbon_patrol",
    "night_cozy",
    "ship_party",
    "duo",
)
GIMI_LEGACY_MAP = {
    "holo_coder": "coder_life",
    "roamer": "roam_tour",
    "familiars": "chibi_squad",
    "conductor": "ribbon_referee",
}
GIMI_AUTO_MAP = {
    "a01": "coder_life", "a02": "roam_tour", "a03": "chibi_squad", "a04": "boba_juggle",
    "a05": "ribbon_referee", "a06": "ribbon_patrol", "a07": "night_cozy", "a08": "ship_party",
}
GIMI_HOME_POSE = {
    "a01": "gimi_coder", "a02": "gimi_wave", "a03": "gimi_glasses", "a04": "gimi_boba",
    "a05": "gimi_ribbon", "a06": "gimi_magnify", "a07": "gimi_juggle", "a08": "gimi_cheer",
}

ANTI_FLIP_IDS = {"a01", "a02", "a03", "a04", "a07"}
GEMI_FLIP_IDS = {"a02", "a04", "a07"}

CLARITY_PRESETS = {
    "subtle": {"twins": 0.72, "boys": 0.48},
    "balanced": {"twins": 0.85, "boys": 0.62},
    "vivid": {"twins": 0.98, "boys": 0.78},
}

SIZE_PRESETS = {
    "micro": {"single_w": 82.0, "single_h": 96.0, "duo_w": 116.0, "duo_h": 88.0, "boy_scale": 0.74},
    "tiny": {"single_w": 102.0, "single_h": 118.0, "duo_w": 144.0, "duo_h": 110.0, "boy_scale": 0.88},
    "small": {"single_w": 126.0, "single_h": 144.0, "duo_w": 178.0, "duo_h": 134.0, "boy_scale": 1.04},
    "medium": {"single_w": 154.0, "single_h": 176.0, "duo_w": 218.0, "duo_h": 164.0, "boy_scale": 1.22},
}

CYCLE_SECONDS = {
    "chill": "8.4s",
    "lively": "5.2s",
    "chaos": "3.4s",
}

FCYCLE_SECONDS = {
    "chill": "0.72s",
    "lively": "0.42s",
    "chaos": "0.28s",
}

ACYCLE_SECONDS = {
    "chill": "0.45s",
    "lively": "0.26s",
    "chaos": "0.18s",
}

ASSIST_QUOTES = {
    "a01": (("3-way brawl! Out of my way!", "#c084fc"), ("Ignore them—your code looks great!", "#7dd3fc")),
    "a02": (("Beam struggle! Don't blink!", "#34d399"), ("Noted! Ready when you are.", "#7dd3fc")),
    "a03": (("Try slicing this Hakai barrage!", "#c084fc"), ("All checks green—nice work!", "#7dd3fc")),
    "a04": (("Solar dive incoming! Brace!", "#fbbf24"), ("Boba break? You earned it!", "#7dd3fc")),
    "a05": (("Hey! Let me out of this bubble!", "#c084fc"), ("Shhh! Dev is coding!", "#a78bfa")),
    "a06": (("A hex barrier?! BOING!", "#34d399"), ("Boys, please—we're shipping!", "#7dd3fc")),
    "a07": (("Afterimage blitz, Saiyan!", "#34d399"), ("Take your time—late-night focus.", "#7dd3fc")),
    "a08": (("Ceasefire! Sky-flares until next PR.", "#fbbf24"), ("Build passed! High five!", "#7dd3fc")),
}

GIMI_MODE_QUOTES = {
    "coder_life": ("Holo-coding—Aha! Bug squashed!", "#7dd3fc"),
    "roam_tour": ("Patrolling the prompt bar—shhh!", "#7dd3fc"),
    "chibi_squad": ("Go chibis! Catch that bug!", "#7dd3fc"),
    "boba_juggle": ("Boba break & star juggling!", "#7dd3fc"),
    "ribbon_referee": ("Astral ribbon—timeout, boys!", "#7dd3fc"),
    "ribbon_patrol": ("Hex shield up—patrolling!", "#7dd3fc"),
    "night_cozy": ("Quick catnap... zZZ... Aha!", "#7dd3fc"),
    "ship_party": ("Shipped! Party & confetti!", "#7dd3fc"),
}

CHAT_DEFS = (
    "<defs>"
    '<radialGradient id="glowGoldTL" cx="0%" cy="6%" r="28%">'
    '<stop offset="0%" stop-color="#d97706" stop-opacity="0.18"/>'
    '<stop offset="48%" stop-color="#991b1b" stop-opacity="0.09"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="glowFelML" cx="4%" cy="50%" r="28%">'
    '<stop offset="0%" stop-color="#10b981" stop-opacity="0.17"/>'
    '<stop offset="55%" stop-color="#059669" stop-opacity="0.07"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="glowPurpBL" cx="6%" cy="88%" r="28%">'
    '<stop offset="0%" stop-color="#9333ea" stop-opacity="0.2"/>'
    '<stop offset="52%" stop-color="#581c87" stop-opacity="0.09"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="glowBlueR" cx="96%" cy="52%" r="26%">'
    '<stop offset="0%" stop-color="#2563eb" stop-opacity="0.14"/>'
    '<stop offset="52%" stop-color="#38bdf8" stop-opacity="0.06"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="auraArena" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#a855f7" stop-opacity="0.2"/>'
    '<stop offset="55%" stop-color="#10b981" stop-opacity="0.12"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="coreClash" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#ffffff" stop-opacity="1"/>'
    '<stop offset="28%" stop-color="#fde047" stop-opacity="0.92"/>'
    '<stop offset="56%" stop-color="#c084fc" stop-opacity="0.72"/>'
    '<stop offset="82%" stop-color="#10b981" stop-opacity="0.4"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="bubFill" cx="34%" cy="30%" r="65%">'
    '<stop offset="0%" stop-color="#e0f2fe" stop-opacity="0.34"/>'
    '<stop offset="55%" stop-color="#a78bfa" stop-opacity="0.18"/>'
    '<stop offset="100%" stop-color="#fde68a" stop-opacity="0.28"/></radialGradient>'
    '<radialGradient id="domePurp" cx="50%" cy="80%" r="65%">'
    '<stop offset="0%" stop-color="#f5d0fe" stop-opacity="0.82"/>'
    '<stop offset="48%" stop-color="#a855f7" stop-opacity="0.48"/>'
    '<stop offset="100%" stop-color="#581c87" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="beamUp" x1="0" y1="1" x2="0" y2="0">'
    '<stop offset="0%" stop-color="#f5d0fe" stop-opacity="0.98"/>'
    '<stop offset="48%" stop-color="#a855f7" stop-opacity="0.85"/>'
    '<stop offset="100%" stop-color="#9333ea" stop-opacity="0.45"/></linearGradient>'
    '<linearGradient id="beamDown" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#d1fae5" stop-opacity="0.98"/>'
    '<stop offset="48%" stop-color="#10b981" stop-opacity="0.85"/>'
    '<stop offset="100%" stop-color="#059669" stop-opacity="0.45"/></linearGradient>'
    '<linearGradient id="cometGold" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#f59e0b" stop-opacity="0"/>'
    '<stop offset="52%" stop-color="#fbbf24" stop-opacity="0.72"/>'
    '<stop offset="100%" stop-color="#fef9c3" stop-opacity="0.98"/></linearGradient>'
    '<linearGradient id="edgeL" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#f59e0b" stop-opacity="0"/>'
    '<stop offset="30%" stop-color="#fbbf24" stop-opacity="0.24"/>'
    '<stop offset="58%" stop-color="#10b981" stop-opacity="0.24"/>'
    '<stop offset="84%" stop-color="#a855f7" stop-opacity="0.24"/>'
    '<stop offset="100%" stop-color="#9333ea" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="edgeR" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0"/>'
    '<stop offset="45%" stop-color="#7dd3fc" stop-opacity="0.18"/>'
    '<stop offset="100%" stop-color="#6366f1" stop-opacity="0"/></linearGradient>'
    '<g id="st"><path d="M0-10C1.2-2.4 2.4-1.2 10 0C2.4 1.2 1.2 2.4 0 10C-1.2 2.4-2.4 1.2-10 0C-2.4-1.2-1.2-2.4 0-10Z"/></g>'
    '<g id="fe"><path d="M0-11C3.2-6 4.2-1 1 8.5L0 12C-1 6-3.2 1-2-5.5C-1-8 0-11 0-11Z" fill="#fde68a" fill-opacity="0.82"/></g>'
    '<radialGradient id="flP" cx="50%" cy="62%" r="54%">'
    '<stop offset="0%" stop-color="#f5d0fe" stop-opacity="0.72"/>'
    '<stop offset="48%" stop-color="#a855f7" stop-opacity="0.46"/>'
    '<stop offset="100%" stop-color="#7e22ce" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="flG" cx="50%" cy="62%" r="54%">'
    '<stop offset="0%" stop-color="#d1fae5" stop-opacity="0.7"/>'
    '<stop offset="48%" stop-color="#10b981" stop-opacity="0.42"/>'
    '<stop offset="100%" stop-color="#047857" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="flY" cx="50%" cy="62%" r="54%">'
    '<stop offset="0%" stop-color="#fef9c3" stop-opacity="0.72"/>'
    '<stop offset="48%" stop-color="#f59e0b" stop-opacity="0.44"/>'
    '<stop offset="100%" stop-color="#b45309" stop-opacity="0"/></radialGradient>'
    '<g id="auP1"><path d="M0-86Q-18-52-24-30Q-34-46-36-22Q-46-8-34 8Q-18 18 0 18Q18 18 34 8Q48-10 34-26Q30-48 22-32Q16-58 0-86Z" fill="url(#flP)"/><path d="M0-68Q-12-40-16-24Q-24-10-16 6Q0 14 16 6Q26-10 16-26Q12-44 0-68Z" fill="#f5d0fe" fill-opacity="0.22"/></g>'
    '<g id="auP2"><path d="M-4-94Q-22-56-30-34Q-42-38-38-14Q-48 2-30 14Q-12 20 0 20Q16 20 34 12Q46-4 32-24Q36-46 24-36Q14-64-4-94Z" fill="url(#flP)"/><path d="M2-74Q-10-44-18-24Q-26-8-14 8Q0 14 16 6Q26-12 18-28Q14-48 2-74Z" fill="#e9d5ff" fill-opacity="0.24"/></g>'
    '<g id="auP3"><path d="M6-88Q-14-56-20-36Q-36-50-38-20Q-48-2-32 10Q-14 18 2 18Q20 18 36 8Q48-12 36-30Q30-52 18-32Q14-60 6-88Z" fill="url(#flP)"/><path d="M-2-70Q-14-42-18-24Q-26-6-12 8Q2 14 16 6Q26-12 16-30Q12-48-2-70Z" fill="#f5d0fe" fill-opacity="0.2"/></g>'
    '<g id="auG1"><path d="M0-84Q-20-52-28-28Q-40-44-40-20Q-50-4-36 10Q-18 18 0 18Q18 18 36 10Q50-6 36-24Q32-48 22-30Q14-56 0-84Z" fill="url(#flG)"/><path d="M0-66Q-14-38-18-22Q-26-8-16 6Q0 14 16 6Q26-10 18-24Q12-42 0-66Z" fill="#d1fae5" fill-opacity="0.22"/></g>'
    '<g id="auG2"><path d="M-6-92Q-24-54-32-32Q-44-36-40-12Q-48 4-30 14Q-12 20 0 20Q16 20 34 12Q48-6 34-26Q38-48 24-34Q12-62-6-92Z" fill="url(#flG)"/><path d="M4-72Q-10-42-18-22Q-26-6-14 8Q0 14 16 6Q26-12 18-26Q14-46 4-72Z" fill="#a7f3d0" fill-opacity="0.24"/></g>'
    '<g id="auG3"><path d="M6-86Q-16-54-22-34Q-38-48-40-18Q-50 0-32 10Q-14 18 2 18Q20 18 38 8Q50-10 38-28Q32-50 20-30Q14-58 6-86Z" fill="url(#flG)"/><path d="M-4-68Q-14-40-18-22Q-26-6-12 8Q2 14 16 6Q26-10 16-28Q12-46-4-68Z" fill="#d1fae5" fill-opacity="0.2"/></g>'
    '<g id="auY1"><path d="M0-88Q-20-54-26-30Q-38-44-38-20Q-48-4-34 10Q-18 18 0 18Q18 18 34 10Q48-6 34-24Q30-46 22-30Q16-58 0-88Z" fill="url(#flY)"/><path d="M0-70Q-12-40-16-24Q-24-8-14 6Q0 14 14 6Q24-10 16-24Q12-44 0-70Z" fill="#fef9c3" fill-opacity="0.24"/></g>'
    '<g id="auY2"><path d="M-4-96Q-22-56-30-34Q-42-38-38-14Q-48 2-30 14Q-12 20 0 20Q16 20 34 12Q46-4 32-24Q36-46 24-36Q14-64-4-96Z" fill="url(#flY)"/><path d="M2-76Q-10-44-18-24Q-26-8-14 8Q0 14 16 6Q26-12 18-28Q14-48 2-76Z" fill="#fef08a" fill-opacity="0.24"/></g>'
    '<g id="auY3"><path d="M6-90Q-14-56-20-36Q-36-48-38-20Q-48-2-32 10Q-14 18 2 18Q20 18 36 8Q48-12 36-30Q30-52 18-32Q14-60 6-90Z" fill="url(#flY)"/><path d="M-2-72Q-14-42-18-24Q-26-6-12 8Q2 14 16 6Q26-12 16-30Q12-48-2-72Z" fill="#fef9c3" fill-opacity="0.22"/></g>'
    '<g id="lt1"><path d="M-18-56L-4-22L-16-2L6 28L-6 58" fill="none" stroke="#fef08a" stroke-width="2" stroke-linecap="round"/><path d="M22-50L8-16L22 10L4 48" fill="none" stroke="#f5d0fe" stroke-width="1.6" stroke-linecap="round"/></g>'
    '<g id="lt2"><path d="M-24-44L-2-14L-20 12L4 52" fill="none" stroke="#d1fae5" stroke-width="2" stroke-linecap="round"/><path d="M16-58L28-24L10 4L24 44" fill="none" stroke="#fef08a" stroke-width="1.6" stroke-linecap="round"/></g>'
    '<g id="lt3"><path d="M-8-62L-24-22L-4 4L-18 54" fill="none" stroke="#e9d5ff" stroke-width="2" stroke-linecap="round"/><path d="M24-40L6-6L26 24L8 56" fill="none" stroke="#6ee7b7" stroke-width="1.7" stroke-linecap="round"/></g>'
    '<g id="bClash">'
    '<circle r="38" fill="url(#coreClash)"/>'
    '<circle r="30" fill="none" stroke="#fef08a" stroke-width="2.6" stroke-opacity="0.92"/>'
    '<circle r="19" fill="none" stroke="#34d399" stroke-width="2.1" stroke-opacity="0.9"/>'
    '<path d="M-36-28L36 28M36-28L-36 28M0-40L0 40M-40 0L40 0" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>'
    '<path d="M-28-22L28 22M28-22L-28 22" stroke="#f59e0b" stroke-width="5.5" stroke-opacity="0.5" stroke-linecap="round"/>'
    '<use href="#st" fill="#ffffff" transform="scale(1.75)"/>'
    "</g>"
    '<g id="bMiniBoom">'
    '<circle r="18" fill="#fef08a" fill-opacity="0.46"/>'
    '<circle r="13" fill="none" stroke="#34d399" stroke-width="2.2" stroke-opacity="0.92"/>'
    '<path d="M-16-14L16 14M16-14L-16 14" stroke="#f5d0fe" stroke-width="2.2" stroke-linecap="round"/>'
    '<use href="#st" fill="#ffffff" transform="scale(.95)"/>'
    "</g>"
    '<g id="bHakai">'
    '<circle r="12" fill="#9333ea" fill-opacity="0.72"/>'
    '<circle r="5.8" fill="#f5d0fe"/>'
    '<path d="M-15-6L-6-2L-10 6M5-7L13-2L7 7" fill="none" stroke="#e9d5ff" stroke-width="1.5" stroke-linecap="round"/>'
    "</g>"
    '<g id="bFel">'
    '<path d="M-13-17C8-10 15-2 15 0C15 2 8 10 -13 17C-2 6 0 2 0 0C0-2-2-6-13-17Z" fill="#34d399" fill-opacity="0.94"/>'
    '<path d="M-5-11C5-5 10-1 10 0C10 1 5 5 -5 11C0 4 2 1 2 0C2-1 0-4-5-11Z" fill="#d1fae5"/>'
    "</g>"
    '<g id="bGold">'
    '<path d="M-13-17C8-10 15-2 15 0C15 2 8 10 -13 17C-2 6 0 2 0 0C0-2-2-6-13-17Z" fill="#f59e0b" fill-opacity="0.94"/>'
    '<path d="M-5-11C5-5 10-1 10 0C10 1 5 5 -5 11C0 4 2 1 2 0C2-1 0-4-5-11Z" fill="#fef9c3"/>'
    "</g>"
    '<g id="bSlashArc">'
    '<path d="M-50-20Q0-48 52-8" fill="none" stroke="#34d399" stroke-width="4.6" stroke-linecap="round"/>'
    '<path d="M-42-15Q0-38 44-5" fill="none" stroke="#ecfdf5" stroke-width="2" stroke-linecap="round"/>'
    "</g>"
    '<g id="bSlashGold">'
    '<path d="M-48 16Q2-34 50-14" fill="none" stroke="#f59e0b" stroke-width="4.4" stroke-linecap="round"/>'
    '<path d="M-40 13Q2-26 42-9" fill="none" stroke="#fef9c3" stroke-width="1.8" stroke-linecap="round"/>'
    "</g>"
    '<g id="bSlashPurp">'
    '<path d="M-48-12Q2 34 50 8" fill="none" stroke="#a855f7" stroke-width="4.4" stroke-linecap="round"/>'
    '<path d="M-40-9Q2 25 42 6" fill="none" stroke="#f5d0fe" stroke-width="1.8" stroke-linecap="round"/>'
    "</g>"
    '<g id="bSpeedLines">'
    '<path d="M-120-260L120 260M-60-280L100 220M-100-140L110 280M20-280L130 160M-120 120L80-280M-40 280L120-220" stroke="#ffffff" stroke-width="1.6" stroke-opacity="0.65" stroke-linecap="round"/>'
    "</g>"
    '<g id="bHexWall">'
    '<polygon points="-92,-22 0,-38 92,-22 92,22 0,38 -92,22" fill="#a78bfa" fill-opacity="0.2" stroke="#fde68a" stroke-width="2.4" stroke-opacity="0.94"/>'
    '<polygon points="-70,-13 0,-25 70,-13 70,13 0,25 -70,13" fill="none" stroke="#c084fc" stroke-width="1.5" stroke-opacity="0.86"/>'
    '<path d="M-50-19L-50 19M0-25L0 25M50-19L50 19" stroke="#fde68a" stroke-opacity="0.5" stroke-width="1.2"/>'
    "</g>"
    '<g id="bZFlash">'
    '<path d="M-3-42L3-42L6 0L3 42L-3 42L-6 0Z" fill="#f5d0fe" fill-opacity="0.96"/>'
    '<path d="M-28 0L28 0" stroke="#c084fc" stroke-width="2.6" stroke-linecap="round"/>'
    "</g>"
    '<g id="bRingP"><ellipse rx="24" ry="7" fill="none" stroke="#f5d0fe" stroke-width="2.6"/></g>'
    '<g id="bRingG"><ellipse rx="24" ry="7" fill="none" stroke="#a7f3d0" stroke-width="2.6"/></g>'
    '<g id="bFirework">'
    '<path d="M0-38L0-14M0 14L0 38M-38 0L-14 0M14 0L38 0M-27-27L-10-10M10 10L27 27M27-27L10-10M-10 10L-27 27" stroke="#fef08a" stroke-width="2.8" stroke-linecap="round"/>'
    '<circle r="22" fill="none" stroke="#c084fc" stroke-width="1.8"/>'
    '<use href="#st" fill="#ffffff" transform="scale(1.3)"/>'
    "</g>"
    '<linearGradient id="beamRightP" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#f5d0fe" stop-opacity="0.98"/><stop offset="45%" stop-color="#a855f7" stop-opacity="0.88"/><stop offset="100%" stop-color="#9333ea" stop-opacity="0.68"/></linearGradient>'
    '<linearGradient id="beamRightG" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#d1fae5" stop-opacity="0.98"/><stop offset="45%" stop-color="#10b981" stop-opacity="0.88"/><stop offset="100%" stop-color="#059669" stop-opacity="0.68"/></linearGradient>'
    "</defs>"
)

CHAT_CSS = (
    ".cy{animation-duration:var(--cycle,4.4s);animation-iteration-count:infinite;animation-timing-function:cubic-bezier(.22,.61,.36,1)}"
    ".sf{animation-duration:var(--fcycle,0.42s);animation-iteration-count:infinite;animation-timing-function:step-end}"
    ".af{animation-duration:var(--acycle,0.26s);animation-iteration-count:infinite;animation-timing-function:step-end}"
    ".sf1{animation-name:sf1}.sf2{animation-name:sf2}.sf3{animation-name:sf3}.sf4{animation-name:sf4}"
    ".af1{animation-name:af1}.af2{animation-name:af2}.af3{animation-name:af3}"
    ".tw-bg{animation:bgTw 4.5s ease-in-out infinite}"
    ".tw-bg2{animation:bgTw 5.8s ease-in-out -2.2s infinite}"
    ".fe-bg{animation:feBg 12s ease-in-out infinite}"
    ".q-l{animation:qFloat 4.6s ease-in-out infinite}"
    ".br-v{animation-name:brV}.br-i{animation-name:brI}.br-s{animation-name:brS}"
    ".br-zf1{animation-name:brZf1}.br-zf2{animation-name:brZf2}.br-spd{animation-name:brSpd}"
    ".br-fls{animation-name:brFls}.br-cl1{animation-name:brCl1}.br-cl2{animation-name:brCl2}"
    ".br-cl3{animation-name:brCl3}.br-sl1{animation-name:brSl1}.br-sl2{animation-name:brSl2}"
    ".br-sl3{animation-name:brSl3}.br-rng{animation-name:brRng}"
    ".bm-v{animation-name:bmV}.bm-i{animation-name:bmI}.bm-s{animation-name:bmS}"
    ".bm-up{animation-name:bmUp}.bm-dn{animation-name:bmDn}.bm-core{animation-name:bmCore}"
    ".bm-rp1{animation-name:bmRp1;animation-timing-function:linear}.bm-rp2{animation-name:bmRp2;animation-timing-function:linear}.bm-rp3{animation-name:bmRp3;animation-timing-function:linear}"
    ".bm-rg1{animation-name:bmRg1;animation-timing-function:linear}.bm-rg2{animation-name:bmRg2;animation-timing-function:linear}.bm-rg3{animation-name:bmRg3;animation-timing-function:linear}"
    ".bm-arc{animation-name:bmArc}"
    ".rg-v{animation-name:rgV}.rg-i{animation-name:rgI}.rg-s{animation-name:rgS}"
    ".rg-b1{animation-name:rgB1;animation-timing-function:linear}.rg-b2{animation-name:rgB2;animation-timing-function:linear}"
    ".rg-b3{animation-name:rgB3;animation-timing-function:linear}.rg-b4{animation-name:rgB4;animation-timing-function:linear}"
    ".rg-b5{animation-name:rgB5;animation-timing-function:linear}.rg-b6{animation-name:rgB6;animation-timing-function:linear}"
    ".rg-b7{animation-name:rgB7;animation-timing-function:linear}.rg-b8{animation-name:rgB8;animation-timing-function:linear}"
    ".rg-e1{animation-name:rgE1}.rg-e2{animation-name:rgE2}.rg-e3{animation-name:rgE3}.rg-e4{animation-name:rgE4}"
    ".rg-f1{animation-name:rgF1;animation-timing-function:linear}.rg-f2{animation-name:rgF2;animation-timing-function:linear}"
    ".hp-s{animation-name:hpS}.hp-v{animation-name:hpV}.hp-i{animation-name:hpI}"
    ".hp-cmt{animation-name:hpCmt}.hp-dm{animation-name:hpDm}.hp-cl{animation-name:hpCl}.hp-fls{animation-name:hpFls}"
    ".bt-s{animation-name:btS}.bt-v{animation-name:btV}.bt-i{animation-name:btI}"
    ".bt-bv{animation-name:btBv}.bt-bi{animation-name:btBi}"
    ".bt-o1{animation-name:btO1}.bt-o2{animation-name:btO2}.bt-cl{animation-name:btCl}"
    ".bk-s{animation-name:bkS}.bk-v{animation-name:bkV}.bk-i{animation-name:bkI}"
    ".bk-wall{animation-name:bkWall}.bk-h1{animation-name:bkH1}.bk-h2{animation-name:bkH2}"
    ".bk-st1{animation-name:bkSt1}.bk-st2{animation-name:bkSt2}.bk-fls{animation-name:bkFls}"
    ".ns-v{animation-name:nsV}.ns-i{animation-name:nsI}.ns-s{animation-name:nsS}"
    ".ns-vg{animation-name:nsVg}.ns-ig{animation-name:nsIg}.ns-sg{animation-name:nsSg}"
    ".ns-sl1{animation-name:nsSl1}.ns-sl2{animation-name:nsSl2}.ns-sl3{animation-name:nsSl3}.ns-cl{animation-name:nsCl}.ns-spd{animation-name:nsSpd}"
    ".cf-s{animation-name:cfS}.cf-i{animation-name:cfI}.cf-v{animation-name:cfV}"
    ".cf-fl1{animation-name:cfFl1;animation-timing-function:linear}.cf-fl2{animation-name:cfFl2;animation-timing-function:linear}.cf-fl3{animation-name:cfFl3;animation-timing-function:linear}"
    ".cf-fw1{animation-name:cfFw1}.cf-fw2{animation-name:cfFw2}.cf-fw3{animation-name:cfFw3}.cf-fw4{animation-name:cfFw4}"
    "@keyframes sf1{0%{opacity:1}25%,100%{opacity:0}}"
    "@keyframes sf2{0%,24.9%{opacity:0}25%{opacity:1}50%,100%{opacity:0}}"
    "@keyframes sf3{0%,49.9%{opacity:0}50%{opacity:1}75%,100%{opacity:0}}"
    "@keyframes sf4{0%,74.9%{opacity:0}75%{opacity:1}100%{opacity:1}}"
    "@keyframes af1{0%{opacity:.92}33.3%,100%{opacity:0}}"
    "@keyframes af2{0%,33.2%{opacity:0}33.3%{opacity:.96}66.6%,100%{opacity:0}}"
    "@keyframes af3{0%,66.5%{opacity:0}66.6%{opacity:.92}100%{opacity:.92}}"
    "@keyframes bgTw{0%,100%{opacity:.16}50%{opacity:.62}}"
    "@keyframes feBg{0%{opacity:0;transform:translateY(-20px) rotate(-14deg)}22%{opacity:.6}100%{opacity:0;transform:translateY(58px) rotate(16deg)}}"
    "@keyframes qFloat{0%,100%{opacity:.88;transform:translateY(0)}50%{opacity:1;transform:translateY(-3px)}}"
    "@keyframes brV{0%,8%{transform:translate(0,0)}11%{opacity:0;transform:translate(0,0) scale(.4)}13%{opacity:0;transform:translate(56px,-244px) scale(.4)}16%{opacity:1;transform:translate(56px,-244px) scale(1.08)}22%{transform:translate(68px,-252px) rotate(8deg)}28%{transform:translate(52px,-236px) rotate(-8deg)}34%{transform:translate(72px,-248px) rotate(10deg)}40%{transform:translate(48px,-238px) rotate(-10deg)}46%{transform:translate(64px,-246px) rotate(14deg)}52%{transform:translate(-18px,-124px) rotate(-16deg)}72%{transform:translate(24px,-16px) rotate(6deg)}100%{transform:translate(0,0)}}"
    "@keyframes brI{0%,10%{transform:translate(0,0) scaleX(-1)}18%{transform:translate(-66px,-24px) scaleX(-1) rotate(10deg)}24%{transform:translate(-50px,-14px) scaleX(-1) rotate(-10deg)}30%{transform:translate(-70px,-30px) scaleX(-1) rotate(12deg)}36%{transform:translate(-48px,-12px) scaleX(-1) rotate(-12deg)}42%{transform:translate(-62px,-22px) scaleX(-1) rotate(14deg)}52%{transform:translate(-148px,46px) scaleX(-1) rotate(-18deg)}74%{transform:translate(-26px,-12px) scaleX(-1) rotate(4deg)}100%{transform:translate(0,0) scaleX(-1)}}"
    "@keyframes brS{0%,10%{transform:translate(0,0)}18%{transform:translate(62px,234px) rotate(14deg)}26%{transform:translate(48px,218px) rotate(-10deg)}34%{transform:translate(68px,232px) rotate(12deg)}42%{transform:translate(54px,224px) rotate(-8deg)}52%{transform:translate(118px,104px) rotate(14deg)}76%{transform:translate(18px,18px) rotate(-4deg)}100%{transform:translate(0,0)}}"
    "@keyframes brZf1{0%,8%,18%,100%{opacity:0;transform:scale(.3)}11%,14%{opacity:1;transform:scale(1.4)}}"
    "@keyframes brZf2{0%,12%,22%,100%{opacity:0;transform:scale(.3)}14%,17%{opacity:1;transform:scale(1.4)}}"
    "@keyframes brSpd{0%,14%,50%,100%{opacity:0}18%,46%{opacity:.38}}"
    "@keyframes brFls{0%,42%,48%,100%{opacity:0}44%{opacity:.32}}"
    "@keyframes brCl1{0%,16%,28%,100%{opacity:0;transform:scale(.2)}21%{opacity:1;transform:scale(1.25) rotate(12deg)}}"
    "@keyframes brCl2{0%,28%,40%,100%{opacity:0;transform:scale(.2)}33%{opacity:1;transform:scale(1.35) rotate(-16deg)}}"
    "@keyframes brCl3{0%,40%,58%,100%{opacity:0;transform:scale(.2)}45%{opacity:1;transform:scale(1.85) rotate(24deg)}}"
    "@keyframes brSl1{0%,18%,30%,100%{opacity:0;transform:scale(.4) rotate(-18deg)}22%{opacity:1;transform:scale(1.35) rotate(12deg)}}"
    "@keyframes brSl2{0%,28%,40%,100%{opacity:0;transform:scale(.4) rotate(22deg)}32%{opacity:1;transform:scale(1.35) rotate(-10deg)}}"
    "@keyframes brSl3{0%,38%,52%,100%{opacity:0;transform:scale(.4) rotate(-12deg)}42%{opacity:1;transform:scale(1.45) rotate(18deg)}}"
    "@keyframes brRng{0%,42%{opacity:0;transform:scale(.3)}52%{opacity:.9;transform:scale(2.1)}66%,100%{opacity:0;transform:scale(3)}}"
    "@keyframes bmV{0%,100%{transform:translate(0,0)}12%{transform:translate(-3px,-5px)}24%{transform:translate(3px,-8px)}38%{transform:translate(-2px,4px)}50%{transform:translate(3px,6px)}64%{transform:translate(-3px,-3px)}78%{transform:translate(2px,3px)}}"
    "@keyframes bmI{0%,100%{transform:translate(0,0)}12%{transform:translate(3px,-4px)}24%{transform:translate(-3px,-7px)}38%{transform:translate(2px,4px)}50%{transform:translate(-3px,7px)}64%{transform:translate(3px,-3px)}78%{transform:translate(-2px,2px)}}"
    "@keyframes bmS{0%,100%{transform:translate(0,0) rotate(-6deg)}24%{transform:translate(152px,106px) rotate(14deg)}48%{transform:translate(14px,246px) rotate(-10deg)}74%{transform:translate(156px,56px) rotate(12deg)}}"
    "@keyframes bmUp{0%,100%{transform:scaleY(1) scaleX(1)}22%{transform:scaleY(1.28) scaleX(1.18)}48%{transform:scaleY(.76) scaleX(.9)}72%{transform:scaleY(1.18) scaleX(1.15)}86%{transform:scaleY(.92)}}"
    "@keyframes bmDn{0%,100%{transform:scaleY(1) scaleX(1)}22%{transform:scaleY(.74) scaleX(.9)}48%{transform:scaleY(1.26) scaleX(1.18)}72%{transform:scaleY(.84) scaleX(.92)}86%{transform:scaleY(1.08)}}"
    "@keyframes bmCore{0%,100%{transform:translate(0,0) scale(1)}14%{transform:translate(-4px,-26px) scale(1.16)}24%{transform:translate(4px,-62px) scale(1.32)}38%{transform:translate(-3px,12px) scale(1.12)}48%{transform:translate(4px,56px) scale(1.3)}64%{transform:translate(-4px,-14px) scale(1.2)}74%{transform:translate(3px,-34px) scale(1.34)}88%{transform:translate(-2px,8px) scale(1.1)}}"
    "@keyframes bmRp1{0%{opacity:0;transform:translate(0,0) scale(.7)}18%{opacity:1}90%{opacity:.95;transform:translate(0,-206px) scale(1.25)}100%{opacity:0;transform:translate(0,-220px) scale(1.4)}}"
    "@keyframes bmRp2{0%,33%{opacity:0;transform:translate(0,0) scale(.7)}48%{opacity:1}94%{opacity:.95;transform:translate(0,-206px) scale(1.25)}100%{opacity:0;transform:translate(0,-220px) scale(1.4)}}"
    "@keyframes bmRp3{0%,66%{opacity:0;transform:translate(0,0) scale(.7)}78%{opacity:1}96%{opacity:.95;transform:translate(0,-206px) scale(1.25)}100%{opacity:0;transform:translate(0,-220px) scale(1.4)}}"
    "@keyframes bmRg1{0%{opacity:0;transform:translate(0,0) scale(.7)}18%{opacity:1}90%{opacity:.95;transform:translate(0,210px) scale(1.25)}100%{opacity:0;transform:translate(0,224px) scale(1.4)}}"
    "@keyframes bmRg2{0%,33%{opacity:0;transform:translate(0,0) scale(.7)}48%{opacity:1}94%{opacity:.95;transform:translate(0,210px) scale(1.25)}100%{opacity:0;transform:translate(0,224px) scale(1.4)}}"
    "@keyframes bmRg3{0%,66%{opacity:0;transform:translate(0,0) scale(.7)}78%{opacity:1}96%{opacity:.95;transform:translate(0,210px) scale(1.25)}100%{opacity:0;transform:translate(0,224px) scale(1.4)}}"
    "@keyframes bmArc{0%,16%,34%,52%,68%,100%{opacity:0;transform:scale(.4)}24%{opacity:1;transform:translate(18px,8px) scale(1.25)}58%{opacity:1;transform:translate(-18px,12px) scale(1.3)}}"
    "@keyframes rgV{0%,100%{transform:translate(0,0)}18%{transform:translate(14px,-152px) rotate(6deg)}42%{transform:translate(4px,-46px) rotate(-4deg)}66%{transform:translate(18px,-198px) rotate(8deg)}86%{transform:translate(6px,-22px)}}"
    "@keyframes rgI{0%,100%{transform:translate(0,0) scaleX(-1)}16%{transform:translate(-34px,112px) scaleX(-1) rotate(14deg)}36%{transform:translate(8px,-96px) scaleX(-1) rotate(-12deg)}58%{transform:translate(-44px,152px) scaleX(-1) rotate(16deg)}80%{transform:translate(6px,-42px) scaleX(-1) rotate(-6deg)}}"
    "@keyframes rgS{0%,100%{transform:translate(0,0)}35%{transform:translate(38px,-22px) rotate(6deg)}72%{transform:translate(-8px,18px) rotate(-4deg)}}"
    "@keyframes rgB1{0%,2%{opacity:0;transform:translate(0,0) scale(.5)}6%{opacity:1;transform:translate(34px,-34px) scale(1)}20%{opacity:1;transform:translate(154px,-158px) scale(1.15)}23%,100%{opacity:0;transform:translate(174px,-178px) scale(1.4)}}"
    "@keyframes rgB2{0%,14%{opacity:0;transform:translate(0,0) scale(.5)}18%{opacity:1;transform:translate(38px,-14px) scale(1)}32%{opacity:1;transform:translate(158px,-60px) scale(1.15)}35%,100%{opacity:0;transform:translate(174px,-68px) scale(1.4)}}"
    "@keyframes rgB3{0%,26%{opacity:0;transform:translate(0,0) scale(.5)}30%{opacity:1;transform:translate(32px,-62px) scale(1)}44%{opacity:1;transform:translate(152px,-236px) scale(1.15)}47%,100%{opacity:0;transform:translate(168px,-258px) scale(1.4)}}"
    "@keyframes rgB4{0%,38%{opacity:0;transform:translate(0,0) scale(.5)}42%{opacity:1;transform:translate(42px,-8px) scale(1)}56%{opacity:1;transform:translate(158px,-28px) scale(1.15)}59%,100%{opacity:0;transform:translate(176px,-34px) scale(1.4)}}"
    "@keyframes rgB5{0%,50%{opacity:0;transform:translate(0,0) scale(.5)}54%{opacity:1;transform:translate(36px,-48px) scale(1)}68%{opacity:1;transform:translate(152px,-198px) scale(1.15)}71%,100%{opacity:0;transform:translate(168px,-218px) scale(1.4)}}"
    "@keyframes rgB6{0%,62%{opacity:0;transform:translate(0,0) scale(.5)}66%{opacity:1;transform:translate(40px,-28px) scale(1)}80%{opacity:1;transform:translate(156px,-106px) scale(1.15)}83%,100%{opacity:0;transform:translate(172px,-118px) scale(1.4)}}"
    "@keyframes rgB7{0%,74%{opacity:0;transform:translate(0,0) scale(.5)}78%{opacity:1;transform:translate(38px,-54px) scale(1)}92%{opacity:1;transform:translate(150px,-210px) scale(1.15)}95%,100%{opacity:0;transform:translate(166px,-232px) scale(1.4)}}"
    "@keyframes rgB8{0%,82%{opacity:0;transform:translate(0,0) scale(.5)}86%{opacity:1;transform:translate(44px,-16px) scale(1)}96%{opacity:1;transform:translate(154px,-58px) scale(1.15)}100%{opacity:0;transform:translate(170px,-66px) scale(1.4)}}"
    "@keyframes rgE1{0%,18%,28%,100%{opacity:0;transform:scale(.3)}22%{opacity:1;transform:scale(1.45)}}"
    "@keyframes rgE2{0%,40%,50%,100%{opacity:0;transform:scale(.3)}44%{opacity:1;transform:scale(1.5)}}"
    "@keyframes rgE3{0%,62%,72%,100%{opacity:0;transform:scale(.3)}66%{opacity:1;transform:scale(1.5)}}"
    "@keyframes rgE4{0%,82%,92%,100%{opacity:0;transform:scale(.3)}86%{opacity:1;transform:scale(1.55)}}"
    "@keyframes rgF1{0%,18%{opacity:0;transform:translate(0,0) scaleX(-1)}24%{opacity:1;transform:translate(-34px,26px) scaleX(-1)}50%{opacity:1;transform:translate(-158px,118px) scaleX(-1)}56%,100%{opacity:0;transform:translate(-176px,134px) scaleX(-1)}}"
    "@keyframes rgF2{0%,56%{opacity:0;transform:translate(0,0) scaleX(-1)}62%{opacity:1;transform:translate(-36px,18px) scaleX(-1)}88%{opacity:1;transform:translate(-158px,82px) scaleX(-1)}94%,100%{opacity:0;transform:translate(-176px,94px) scaleX(-1)}}"
    "@keyframes hpS{0%,8%{transform:translate(0,0)}22%{transform:translate(0,-72px) rotate(-6deg)}42%{transform:translate(0,388px) rotate(10deg)}48%{transform:translate(-8px,378px) rotate(-8deg)}54%{transform:translate(8px,382px) rotate(8deg)}72%{transform:translate(10px,104px) rotate(-4deg)}100%{transform:translate(0,0)}}"
    "@keyframes hpV{0%,34%{transform:translate(0,0) scale(1)}44%{transform:translate(-4px,-12px) scale(1.1)}52%{transform:translate(4px,6px) scale(.94)}66%{transform:translate(0,-6px) scale(1.04)}100%{transform:translate(0,0)}}"
    "@keyframes hpI{0%,38%{transform:translate(0,0) scaleX(-1)}48%{transform:translate(44px,-176px) scaleX(-1) rotate(-28deg)}68%{transform:translate(18px,-52px) scaleX(-1) rotate(14deg)}100%{transform:translate(0,0) scaleX(-1)}}"
    "@keyframes hpCmt{0%,22%,52%,100%{opacity:0;transform:translate(0,-72px) scaleY(.4)}32%{opacity:.96;transform:translate(0,22px) scaleY(1.25)}44%{opacity:1;transform:translate(0,336px) scaleY(1.6)}}"
    "@keyframes hpDm{0%,36%{opacity:0;transform:scale(.22)}46%{opacity:1;transform:scale(1.28)}64%{opacity:.72;transform:scale(1.75)}80%,100%{opacity:0;transform:scale(2.1)}}"
    "@keyframes hpCl{0%,40%{opacity:0;transform:scale(.25)}46%{opacity:1;transform:scale(1.9)}62%,100%{opacity:0;transform:scale(2.6)}}"
    "@keyframes hpFls{0%,42%,49%,100%{opacity:0}44%{opacity:.34}}"
    "@keyframes btS{0%,100%{transform:translate(0,0) rotate(-3deg)}50%{transform:translate(18px,-22px) rotate(4deg)}}"
    "@keyframes btV{0%{transform:translate(0,0) rotate(-6deg)}14%{transform:translate(-26px,-38px) rotate(12deg)}26%{transform:translate(22px,-66px) rotate(-14deg)}38%{transform:translate(-18px,-18px) rotate(10deg)}48%{transform:translate(36px,-104px) rotate(16deg)}60%{transform:translate(28px,-92px) rotate(-10deg)}78%,100%{transform:translate(0,0) rotate(-6deg)}}"
    "@keyframes btI{0%{transform:translate(0,0) scaleX(-1) rotate(6deg)}14%{transform:translate(24px,34px) scaleX(-1) rotate(-14deg)}26%{transform:translate(-26px,-42px) scaleX(-1) rotate(12deg)}38%{transform:translate(20px,18px) scaleX(-1) rotate(-10deg)}48%{transform:translate(-44px,82px) scaleX(-1) rotate(16deg)}60%{transform:translate(-34px,66px) scaleX(-1) rotate(-10deg)}78%,100%{transform:translate(0,0) scaleX(-1) rotate(6deg)}}"
    "@keyframes btBv{0%,42%{opacity:1;transform:scale(1)}46%,74%{opacity:0;transform:scale(1.55)}82%{opacity:1;transform:scale(1.16)}90%,100%{opacity:1;transform:scale(1)}}"
    "@keyframes btBi{0%,42%{opacity:1;transform:scale(1)}46%,74%{opacity:0;transform:scale(1.55)}82%{opacity:1;transform:scale(1.16)}90%,100%{opacity:1;transform:scale(1)}}"
    "@keyframes btO1{0%,64%{opacity:0;transform:translate(0,0) scale(.5)}70%{opacity:1;transform:translate(-96px,14px) scale(1.15)}80%{opacity:1;transform:translate(-186px,32px) scale(1.3)}84%,100%{opacity:0;transform:translate(-186px,32px) scale(1.7)}}"
    "@keyframes btO2{0%,66%{opacity:0;transform:translate(0,0) scale(.5)}72%{opacity:1;transform:translate(-44px,-38px) scale(1.15)}82%{opacity:1;transform:translate(-84px,-84px) scale(1.3)}86%,100%{opacity:0;transform:translate(-84px,-84px) scale(1.7)}}"
    "@keyframes btCl{0%,46%,60%,100%{opacity:0;transform:scale(.25)}52%{opacity:1;transform:scale(1.4)}}"
    "@keyframes bkS{0%,100%{transform:translate(0,0)}50%{transform:translate(14px,-20px) rotate(3deg)}}"
    "@keyframes bkV{0%,6%{transform:translate(0,0)}28%{transform:translate(66px,-188px) scaleX(1.12) scaleY(.92) rotate(10deg)}34%{transform:translate(62px,-176px) scaleX(.84) scaleY(1.2) rotate(-18deg)}54%{transform:translate(-18px,22px) rotate(-12deg)}74%,100%{transform:translate(0,0)}}"
    "@keyframes bkI{0%,8%{transform:translate(0,0) scaleX(-1)}30%{transform:translate(-64px,168px) scaleX(-1.12) scaleY(.92) rotate(12deg)}36%{transform:translate(-58px,154px) scaleX(-.84) scaleY(1.2) rotate(-18deg)}56%{transform:translate(20px,-24px) scaleX(-1) rotate(-12deg)}76%,100%{transform:translate(0,0) scaleX(-1)}}"
    "@keyframes bkWall{0%,24%,100%{opacity:.72;transform:scaleX(.96)}32%{opacity:1;transform:scaleX(1.14) scaleY(1.12)}42%{opacity:.92;transform:scaleX(.94) scaleY(.9)}58%{opacity:.78;transform:scaleX(1)}}"
    "@keyframes bkH1{0%,24%,42%,100%{opacity:0;transform:scale(.25)}30%{opacity:1;transform:scale(1.45)}}"
    "@keyframes bkH2{0%,26%,44%,100%{opacity:0;transform:scale(.25)}32%{opacity:1;transform:scale(1.45)}}"
    "@keyframes bkSt1{0%,28%{opacity:0;transform:translate(0,0) rotate(0)}34%{opacity:1;transform:translate(-26px,-34px) rotate(140deg)}58%{opacity:0;transform:translate(-44px,-58px) rotate(320deg)}100%{opacity:0}}"
    "@keyframes bkSt2{0%,30%{opacity:0;transform:translate(0,0) rotate(0)}36%{opacity:1;transform:translate(28px,28px) rotate(-140deg)}60%{opacity:0;transform:translate(48px,48px) rotate(-320deg)}100%{opacity:0}}"
    "@keyframes bkFls{0%,29%,36%,100%{opacity:0}31%{opacity:.28}}"
    "@keyframes nsV{0%,100%{transform:translate(0,0)}18%{transform:translate(148px,-248px) rotate(12deg)}38%{transform:translate(10px,-348px) rotate(-8deg)}60%{transform:translate(132px,-118px) rotate(14deg)}82%{transform:translate(18px,-24px)}}"
    "@keyframes nsI{0%,100%{transform:translate(0,0) scaleX(-1)}18%{transform:translate(-142px,146px) scaleX(-1) rotate(12deg)}38%{transform:translate(-14px,-14px) scaleX(-1) rotate(-10deg)}60%{transform:translate(-134px,238px) scaleX(-1) rotate(16deg)}82%{transform:translate(-16px,22px) scaleX(-1)}}"
    "@keyframes nsS{0%,100%{transform:translate(0,0)}26%{transform:translate(128px,174px) rotate(12deg)}58%{transform:translate(14px,286px) rotate(-8deg)}84%{transform:translate(76px,82px)}}"
    "@keyframes nsVg{0%,100%{opacity:0;transform:translate(0,0)}16%,28%{opacity:.38;transform:translate(106px,-176px)}36%,48%{opacity:.34;transform:translate(10px,-258px)}58%,70%{opacity:.34;transform:translate(94px,-88px)}}"
    "@keyframes nsIg{0%,100%{opacity:0;transform:translate(0,0) scaleX(-1)}16%,28%{opacity:.38;transform:translate(-104px,106px) scaleX(-1)}36%,48%{opacity:.34;transform:translate(-10px,0) scaleX(-1)}58%,70%{opacity:.34;transform:translate(-98px,178px) scaleX(-1)}}"
    "@keyframes nsSg{0%,100%{opacity:0;transform:translate(0,0)}24%,36%{opacity:.34;transform:translate(88px,118px)}56%,68%{opacity:.32;transform:translate(12px,210px)}}"
    "@keyframes nsSl1{0%,14%,28%,56%,70%,100%{opacity:0;transform:scale(.4) rotate(-22deg)}20%,62%{opacity:1;transform:scale(1.4) rotate(10deg)}}"
    "@keyframes nsSl2{0%,34%,48%,78%,92%,100%{opacity:0;transform:scale(.4) rotate(24deg)}40%,84%{opacity:1;transform:scale(1.4) rotate(-10deg)}}"
    "@keyframes nsSl3{0%,22%,36%,64%,78%,100%{opacity:0;transform:scale(.4) rotate(-12deg)}28%,70%{opacity:1;transform:scale(1.38) rotate(18deg)}}"
    "@keyframes nsCl{0%,16%,28%,36%,48%,58%,70%,100%{opacity:0;transform:scale(.25)}21%,41%,63%{opacity:1;transform:scale(1.4)}}"
    "@keyframes nsSpd{0%,16%,44%,60%,80%,100%{opacity:0}20%,40%,64%,76%{opacity:.32}}"
    "@keyframes cfS{0%,100%{transform:translate(0,0)}50%{transform:translate(14px,-24px) rotate(3deg)}}"
    "@keyframes cfI{0%,100%{transform:translate(0,0) scaleX(-1)}50%{transform:translate(-12px,-20px) scaleX(-1) rotate(-3deg)}}"
    "@keyframes cfV{0%,100%{transform:translate(0,0)}50%{transform:translate(10px,-16px)}}"
    "@keyframes cfFl1{0%,6%{opacity:0;transform:translate(0,0) scale(.5)}14%{opacity:1;transform:translate(0,-120px) scale(1.1)}30%{opacity:1;transform:translate(0,-344px) scale(1.15)}34%,100%{opacity:0;transform:translate(0,-368px) scale(1.4)}}"
    "@keyframes cfFl2{0%,28%{opacity:0;transform:translate(0,0) scale(.5)}36%{opacity:1;transform:translate(0,-100px) scale(1.1)}52%{opacity:1;transform:translate(0,-280px) scale(1.15)}56%,100%{opacity:0;transform:translate(0,-300px) scale(1.4)}}"
    "@keyframes cfFl3{0%,50%{opacity:0;transform:translate(0,0) scale(.5)}58%{opacity:1;transform:translate(0,-90px) scale(1.1)}74%{opacity:1;transform:translate(0,-228px) scale(1.15)}78%,100%{opacity:0;transform:translate(0,-248px) scale(1.4)}}"
    "@keyframes cfFw1{0%,30%{opacity:0;transform:scale(.2)}38%{opacity:1;transform:scale(1.4)}56%,100%{opacity:0;transform:scale(2.2)}}"
    "@keyframes cfFw2{0%,52%{opacity:0;transform:scale(.2)}60%{opacity:1;transform:scale(1.45)}78%,100%{opacity:0;transform:scale(2.3)}}"
    "@keyframes cfFw3{0%,74%{opacity:0;transform:scale(.2)}82%{opacity:1;transform:scale(1.4)}98%,100%{opacity:0;transform:scale(2.1)}}"
    "@keyframes cfFw4{0%,12%{opacity:0;transform:scale(.2)}20%{opacity:1;transform:scale(1.25)}38%,100%{opacity:0;transform:scale(1.9)}}"
    "@media(prefers-reduced-motion:reduce){"
    ".cy,.sf,.af,.tw-bg,.tw-bg2,.fe-bg,.q-l{animation:none}"
    ".sf2,.sf3,.sf4,.af2,.af3,"
    ".br-zf1,.br-zf2,.br-spd,.br-fls,.br-cl1,.br-cl2,.br-cl3,.br-sl1,.br-sl2,.br-sl3,.br-rng,"
    ".bm-rp1,.bm-rp2,.bm-rp3,.bm-rg1,.bm-rg2,.bm-rg3,.bm-arc,"
    ".rg-b1,.rg-b2,.rg-b3,.rg-b4,.rg-b5,.rg-b6,.rg-b7,.rg-b8,.rg-e1,.rg-e2,.rg-e3,.rg-e4,.rg-f1,.rg-f2,"
    ".hp-cmt,.hp-dm,.hp-cl,.hp-fls,.bt-o1,.bt-o2,.bt-cl,.bk-h1,.bk-h2,.bk-st1,.bk-st2,.bk-fls,"
    ".ns-vg,.ns-ig,.ns-sg,.ns-sl1,.ns-sl2,.ns-sl3,.ns-cl,.ns-spd,"
    ".cf-fl1,.cf-fl2,.cf-fl3,.cf-fw1,.cf-fw2,.cf-fw3,.cf-fw4{opacity:0}}"
)

TWINS_DEFS = (
    "<defs>"
    '<radialGradient id="auraTwinL" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#a78bfa" stop-opacity="0.18"/>'
    '<stop offset="56%" stop-color="#38bdf8" stop-opacity="0.08"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="auraTwinR" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0.18"/>'
    '<stop offset="56%" stop-color="#6366f1" stop-opacity="0.08"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    "</defs>"
)

TWINS_CSS = (
    ".tw-calm{animation:twCalm 4.2s ease-in-out infinite}"
    ".tw-calm-alt{animation:twCalm 4.6s ease-in-out -2.1s infinite}"
    ".q-t{animation:qFloat 5s ease-in-out infinite}"
    "@keyframes twCalm{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}"
    "@keyframes qFloat{0%,100%{opacity:.88;transform:translateY(0)}50%{opacity:1;transform:translateY(-2.5px)}}"
    "@media(prefers-reduced-motion:reduce){.tw-calm,.tw-calm-alt,.q-t{animation:none}}"
)


def render_quote_pill(text, accent, anchor_x, top_y, min_x=8.0, max_x=856.0, cls="q-t"):
    safe = xml_escape(text)
    pw = max(106, min(232, int(len(text) * 5.05) + 22))
    ph = 20
    px = round(max(min_x, min(max_x - pw, float(anchor_x) - pw / 2.0)), 1)
    py = round(max(12.0, top_y - ph - 8), 1)
    tx = round(max(px + 14.0, min(px + pw - 14.0, float(anchor_x))), 1)
    cx = round(px + pw / 2.0, 1)
    ty = round(py + 13.2, 1)
    pts = f"{tx - 4},{py + ph - 0.5} {tx + 4},{py + ph - 0.5} {tx},{py + ph + 4.5}"
    return (
        f'<g class="{cls}">'
        f'<polygon points="{pts}" fill="#0c0e15" fill-opacity="0.9" stroke="{accent}" stroke-opacity="0.65" stroke-width="0.8"/>'
        f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="#0c0e15" fill-opacity="0.9" stroke="{accent}" stroke-opacity="0.68" stroke-width="0.9"/>'
        f'<text x="{cx}" y="{ty}" text-anchor="middle" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="8.4" font-weight="600" fill="#f4f4f5">{safe}</text>'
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
        self.gimi_dir = os.path.join(self.pack_assets, "gimi")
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
        for k in BOY_KEYS:
            with open(os.path.join(self.sprites_dir, f"{k}.webp"), "rb") as f:
                self.sprites_b64[k] = base64.b64encode(f.read()).decode("ascii")

        with open(os.path.join(self.gimi_dir, "gimi_sprites.json"), "r", encoding="utf-8") as f:
            self.gimi_meta = json.load(f)
        self.gimi_b64 = {}
        for k in GIMI_KEYS:
            with open(os.path.join(self.gimi_dir, f"{k}.webp"), "rb") as f:
                self.gimi_b64[k] = base64.b64encode(f.read()).decode("ascii")

        os.makedirs(self.data_dir, exist_ok=True)
        self.chat_bg_b64 = ""
        chat_bg_path = os.path.join(self.pack_assets, "chat-bg.webp")
        if os.path.exists(chat_bg_path):
            with open(chat_bg_path, "rb") as f:
                self.chat_bg_b64 = base64.b64encode(f.read()).decode("ascii")
        self.home_bg_exists = os.path.exists(os.path.join(self.pack_assets, "home-bg.webp"))
        self.last_reaction = ""
        self.stats_engine = LiveStatsEngine(auto_fetch=not static_default)
        self.state = self._load_state()
        if static_default or self._needs_migration_render or not self._theme_files_ready():
            self.render_live_svgs(static_default=static_default)

    def _default_state(self):
        return {
            "chatScene": "a01",
            "homeScene": "a05",
            "filter": "all",
            "fight": "lively",
            "gimiMode": "auto",
            "gimiSide": "right",
            "chatGimi": "off",
            "chatBg": "off",
            "twinsLayout": "split",
            "clarity": "balanced",
            "size": "small",
            "quotes": True,
            "intervalMinutes": 0,
            "lastShuffleTs": time.time(),
            "rev": 0,
            "hearts": 0,
            "selectedConvId": "",
            "valueTab": "auto",
            "quotaTab": "gemini",
            "stateVersion": 21,
        }

    def _theme_files_ready(self):
        if not os.path.exists(self.theme_path):
            return False
        try:
            with open(self.theme_path, "r", encoding="utf-8") as f:
                obj = json.load(f)
            wps = obj.get("wallpapers") or {}
            if "chat" not in wps:
                return False
            want_col = self.state.get("chatGimi", "off") != "off"
            if ("chatColumn" in wps) != want_col:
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
        self._needs_migration_render = False
        if os.path.exists(self.state_path):
            try:
                with open(self.state_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    old_ver = int(loaded.get("stateVersion", 0) or 0)
                    st.update(loaded)
                    if old_ver < 21:
                        st["chatBg"] = "off"
                        st["chatGimi"] = "off"
                        st["intervalMinutes"] = 0
                        st["stateVersion"] = 21
                        self._needs_migration_render = True
            except Exception as exc:
                sys.stderr.write(f"Failed to load assistant_state.json: {exc}\n")
        if st.get("chatScene") not in self.scenes_by_id:
            st["chatScene"] = "a01"
        if st.get("homeScene") not in self.scenes_by_id:
            st["homeScene"] = "a05"
        if st.get("filter") not in ("all", "brawl", "breakup"):
            st["filter"] = "all"
        if st.get("fight") not in CYCLE_SECONDS:
            st["fight"] = "lively"
        st["gimiMode"] = GIMI_LEGACY_MAP.get(st.get("gimiMode"), st.get("gimiMode"))
        if st.get("gimiMode") not in GIMI_VALID_MODES:
            st["gimiMode"] = "auto"
        if st.get("gimiSide") not in ("right", "left"):
            st["gimiSide"] = "right"
        if st.get("chatGimi") not in ("off", "right", "left", "duo"):
            st["chatGimi"] = "off"
        if st.get("chatBg") not in CHAT_BG_OPACITY:
            st["chatBg"] = "off"
        try:
            st["hearts"] = max(0, int(st.get("hearts", 0)))
        except Exception:
            st["hearts"] = 0
        if not isinstance(st.get("selectedConvId"), str):
            st["selectedConvId"] = ""
        if st.get("valueTab") not in ("auto", "gemini", "claude"):
            st["valueTab"] = "auto"
        if st.get("quotaTab") not in ("gemini", "claude"):
            st["quotaTab"] = "gemini"
        if st.get("twinsLayout") not in ("split", "right", "left"):
            st["twinsLayout"] = "split"
        if st.get("clarity") not in CLARITY_PRESETS:
            st["clarity"] = "balanced"
        if st.get("size") not in SIZE_PRESETS:
            st["size"] = "small"
        st["quotes"] = bool(st.get("quotes", True))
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
        if self._needs_migration_render:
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

    def _atomic_write_theme_json(self, home_src, chat_src, chatcol_src=None):
        wallpapers = {
            "home": {"src": home_src, "rendering": "auto", "opacity": 1},
            "chat": {"src": chat_src, "rendering": "auto", "opacity": 1},
        }
        if chatcol_src:
            wallpapers["chatColumn"] = {"src": chatcol_src, "rendering": "auto", "opacity": 1}
        theme_obj = {
            "id": "pantheon-assistant",
            "label": "The Pantheon — Coding Assistant (Solo Gimi)",
            "mode": "dark",
            "seeds": {
                "homeGlow": "#38bdf826",
            },
            "wallpapers": wallpapers,
        }
        os.makedirs(os.path.dirname(self.theme_path), exist_ok=True)
        tmp = self.theme_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(theme_obj, f, indent=2)
            f.write("\n")
        os.replace(tmp, self.theme_path)

    def _prune_live_svgs(self, keep_rev=None):
        if not os.path.isdir(self.live_dir):
            return
        for prefix in ("chat-", "chatcol-", "home-"):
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

    def _aura_svg(self, aura_prefix, scale_val=1.0, cy=-6.0):
        if not aura_prefix:
            return ""
        s = round(scale_val, 2)
        return (
            f'<g transform="translate(0,{cy}) scale({s})">'
            f'<use class="af af1" href="#{aura_prefix}1"/>'
            f'<use class="af af2" opacity="0" href="#{aura_prefix}2"/>'
            f'<use class="af af3" opacity="0" href="#{aura_prefix}3"/>'
            "</g>"
        )

    def _lightning_svg(self, scale_val=1.0, cy=-46.0):
        s = round(scale_val, 2)
        return (
            f'<g transform="translate(0,{cy}) scale({s})">'
            '<use class="af af1" href="#lt1"/>'
            '<use class="af af2" opacity="0" href="#lt2"/>'
            '<use class="af af3" opacity="0" href="#lt3"/>'
            "</g>"
        )

    def _sprite_cycle_boy(self, frames, mw, mh, ax, ay, motion_cls, aura_prefix=None, extra_svg="", mirror=False):
        aura = self._aura_svg(aura_prefix, scale_val=max(0.85, mh / 96.0), cy=-4.0)
        imgs = []
        if len(frames) == 1:
            skey = frames[0]
            dw, dh = fit_dim(self.sprites_meta[skey], mw, mh)
            href = f"data:image/webp;base64,{self.sprites_b64[skey]}"
            imgs.append(f'<image x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" width="{dw}" height="{dh}" href="{href}"/>')
        else:
            for idx, skey in enumerate(frames):
                dw, dh = fit_dim(self.sprites_meta[skey], mw, mh)
                href = f"data:image/webp;base64,{self.sprites_b64[skey]}"
                op = 1 if idx == 0 else 0
                fcls = f"sf sf{idx + 1}"
                imgs.append(
                    f'<image class="{fcls}" opacity="{op}" x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" '
                    f'width="{dw}" height="{dh}" href="{href}"/>'
                )
        body = aura + "".join(imgs)
        if mirror:
            body = f'<g transform="scale(-1,1)">{body}</g>'
        inner = body + extra_svg
        return f'<g transform="translate({ax},{ay})"><g class="cy {motion_cls}">{inner}</g></g>'

    def _ghost_boy(self, skey, mw, mh, ax, ay, motion_cls):
        dw, dh = fit_dim(self.sprites_meta[skey], mw, mh)
        href = f"data:image/webp;base64,{self.sprites_b64[skey]}"
        return (
            f'<g transform="translate({ax},{ay})"><g class="cy {motion_cls}" opacity="0">'
            f'<image x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" width="{dw}" height="{dh}" href="{href}"/>'
            "</g></g>"
        )

    def _bubble_overlay(self, radius, cy, cls):
        rx = round(radius * 0.22, 1)
        ry = round(radius * 0.12, 1)
        hx = round(-radius * 0.34, 1)
        hy = round(cy - radius * 0.34, 1)
        return (
            f'<g class="cy {cls}">'
            f'<circle cx="0" cy="{cy}" r="{radius}" fill="url(#bubFill)" stroke="#e9d5ff" stroke-width="2" stroke-opacity="0.9"/>'
            f'<ellipse cx="{hx}" cy="{hy}" rx="{rx}" ry="{ry}" fill="#ffffff" fill-opacity="0.52" transform="rotate(-25)"/>'
            "</g>"
        )

    def _build_boys_arena(self, aid, fight_mode, bs):
        parts = [f'<ellipse cx="130" cy="410" rx="{round(120 * bs, 1)}" ry="{round(296 * bs, 1)}" fill="url(#auraArena)"/>']
        veg_strip = ("veg_f1", "veg_f2", "veg_f3", "veg_f4")
        ill_strip = ("ill_f1", "ill_f2", "ill_f3", "ill_f4")
        sang_strip = ("sang_f1", "sang_f2", "sang_f3", "sang_f4")

        if fight_mode == "brawl_3way":
            parts.append('<g transform="translate(130,390)"><g class="cy br-spd" opacity="0"><use href="#bSpeedLines"/></g></g>')
            parts.append(self._sprite_cycle_boy(sang_strip, 96 * bs, 110 * bs, 64, 178, "br-s", aura_prefix="auY"))
            parts.append(self._sprite_cycle_boy(ill_strip, 102 * bs, 106 * bs, 200, 444, "br-i", aura_prefix="auG"))
            parts.append(self._sprite_cycle_boy(veg_strip, 92 * bs, 106 * bs, 64, 668, "br-v", aura_prefix="auP"))
            parts.append('<g transform="translate(64,620)"><g class="cy br-zf1" opacity="0"><use href="#bZFlash"/></g></g>')
            parts.append('<g transform="translate(128,412)"><g class="cy br-zf2" opacity="0"><use href="#bZFlash"/></g></g>')
            parts.append('<g transform="translate(128,408)"><g class="cy br-sl1" opacity="0"><use href="#bSlashArc"/></g></g>')
            parts.append('<g transform="translate(132,400)"><g class="cy br-sl2" opacity="0"><use href="#bSlashGold"/></g></g>')
            parts.append('<g transform="translate(130,416)"><g class="cy br-sl3" opacity="0"><use href="#bSlashPurp"/></g></g>')
            parts.append('<g transform="translate(128,406)"><g class="cy br-cl1" opacity="0"><use href="#bMiniBoom" transform="scale(1.3)"/></g></g>')
            parts.append('<g transform="translate(134,402)"><g class="cy br-cl2" opacity="0"><use href="#bMiniBoom" transform="scale(1.5)"/></g></g>')
            parts.append('<g transform="translate(130,404)"><g class="cy br-rng" opacity="0"><circle r="48" fill="none" stroke="#c084fc" stroke-width="2.8"/></g></g>')
            parts.append('<g transform="translate(130,404)"><g class="cy br-cl3" opacity="0"><use href="#bClash" transform="scale(1.15)"/></g></g>')
            parts.append('<rect class="cy br-fls" x="0" y="0" width="260" height="760" fill="#ffffff" opacity="0"/>')

        elif fight_mode == "aerial_duel":
            parts.append(
                '<g transform="translate(130,618)"><g class="cy bm-up" style="transform-origin:0 0">'
                '<rect x="-17" y="-232" width="34" height="232" rx="16" fill="url(#beamUp)"/>'
                '<rect x="-7" y="-232" width="14" height="232" rx="7" fill="#ffffff" fill-opacity="0.8"/>'
                "</g></g>"
            )
            parts.append(
                '<g transform="translate(130,152)"><g class="cy bm-dn" style="transform-origin:0 0">'
                '<rect x="-17" y="0" width="34" height="238" rx="16" fill="url(#beamDown)"/>'
                '<rect x="-7" y="0" width="14" height="238" rx="7" fill="#ecfdf5" fill-opacity="0.84"/>'
                "</g></g>"
            )
            parts.append('<g transform="translate(130,602)"><g class="cy bm-rp1" opacity="0"><use href="#bRingP"/></g></g>')
            parts.append('<g transform="translate(130,602)"><g class="cy bm-rp2" opacity="0"><use href="#bRingP"/></g></g>')
            parts.append('<g transform="translate(130,602)"><g class="cy bm-rp3" opacity="0"><use href="#bRingP"/></g></g>')
            parts.append('<g transform="translate(130,164)"><g class="cy bm-rg1" opacity="0"><use href="#bRingG"/></g></g>')
            parts.append('<g transform="translate(130,164)"><g class="cy bm-rg2" opacity="0"><use href="#bRingG"/></g></g>')
            parts.append('<g transform="translate(130,164)"><g class="cy bm-rg3" opacity="0"><use href="#bRingG"/></g></g>')
            parts.append(self._sprite_cycle_boy(("illidan_eyebeam",), 110 * bs, 110 * bs, 130, 178, "bm-i", aura_prefix="auG"))
            parts.append(self._sprite_cycle_boy(("vegeta_beam",), 102 * bs, 112 * bs, 130, 694, "bm-v", aura_prefix="auP"))
            parts.append(self._sprite_cycle_boy(sang_strip, 90 * bs, 104 * bs, 52, 316, "bm-s", aura_prefix="auY"))
            parts.append(
                '<g transform="translate(130,388)"><g class="cy bm-core">'
                '<use href="#bClash" transform="scale(1.22)"/>'
                f'{self._lightning_svg(scale_val=1.18, cy=0.0)}'
                "</g></g>"
            )
            parts.append('<g transform="translate(128,412)"><g class="cy bm-arc" opacity="0"><use href="#bSlashGold"/></g></g>')

        elif fight_mode == "veg_vs_ill":
            parts.append(self._sprite_cycle_boy(sang_strip, 88 * bs, 100 * bs, 52, 152, "rg-s", aura_prefix="auY"))
            parts.append(self._sprite_cycle_boy(("veg_f4", "veg_f2", "veg_f4", "veg_f1"), 96 * bs, 106 * bs, 60, 668, "rg-v", aura_prefix="auP"))
            parts.append(self._sprite_cycle_boy(ill_strip, 104 * bs, 106 * bs, 202, 396, "rg-i", aura_prefix="auG"))
            for idx, by in enumerate((616, 530, 590, 472, 560, 502, 578, 490), start=1):
                parts.append(f'<g transform="translate(84,{by})"><g class="cy rg-b{idx}" opacity="0"><use href="#bHakai"/></g></g>')
            parts.append('<g transform="translate(192,438)"><g class="cy rg-e1" opacity="0"><use href="#bMiniBoom"/></g></g>')
            parts.append('<g transform="translate(182,318)"><g class="cy rg-e2" opacity="0"><use href="#bMiniBoom"/></g></g>')
            parts.append('<g transform="translate(196,464)"><g class="cy rg-e3" opacity="0"><use href="#bMiniBoom"/></g></g>')
            parts.append('<g transform="translate(186,368)"><g class="cy rg-e4" opacity="0"><use href="#bMiniBoom" transform="scale(1.25)"/></g></g>')
            parts.append('<g transform="translate(184,380)"><g class="cy rg-f1" opacity="0"><use href="#bFel"/></g></g>')
            parts.append('<g transform="translate(188,430)"><g class="cy rg-f2" opacity="0"><use href="#bFel"/></g></g>')

        elif fight_mode == "hakai_pillar":
            parts.append(
                '<g transform="translate(130,620)"><g class="cy hp-dm" opacity="0">'
                '<ellipse cx="0" cy="-42" rx="112" ry="128" fill="url(#domePurp)"/>'
                '<circle cx="0" cy="-42" r="82" fill="none" stroke="#e9d5ff" stroke-width="2.6"/>'
                f'{self._lightning_svg(scale_val=1.45, cy=-46.0)}'
                "</g></g>"
            )
            parts.append('<g transform="translate(130,196)"><g class="cy hp-cmt" opacity="0"><rect x="-15" y="-128" width="30" height="128" rx="15" fill="url(#cometGold)"/></g></g>')
            parts.append(self._sprite_cycle_boy(sang_strip, 100 * bs, 114 * bs, 130, 178, "hp-s", aura_prefix="auY"))
            parts.append(self._sprite_cycle_boy(ill_strip, 96 * bs, 102 * bs, 198, 434, "hp-i", aura_prefix="auG"))
            parts.append(self._sprite_cycle_boy(("vegeta_beam", "veg_f4", "vegeta_beam", "veg_f2"), 96 * bs, 110 * bs, 130, 686, "hp-v", aura_prefix="auP"))
            parts.append('<g transform="translate(130,554)"><g class="cy hp-cl" opacity="0"><use href="#bClash" transform="scale(1.22)"/></g></g>')
            parts.append('<rect class="cy hp-fls" x="0" y="0" width="260" height="760" fill="#ffffff" opacity="0"/>')

        elif fight_mode == "bubble_timeout":
            parts.append(self._sprite_cycle_boy(sang_strip, 94 * bs, 108 * bs, 128, 174, "bt-s", aura_prefix="auY"))
            parts.append(
                self._sprite_cycle_boy(
                    veg_strip, 86 * bs, 100 * bs, 84, 594, "bt-v", aura_prefix="auP",
                    extra_svg=self._bubble_overlay(round(58 * bs, 1), round(-46 * bs, 1), "bt-bv"),
                )
            )
            parts.append(
                self._sprite_cycle_boy(
                    ill_strip, 94 * bs, 100 * bs, 178, 392, "bt-i", aura_prefix="auG",
                    extra_svg=self._bubble_overlay(round(62 * bs, 1), round(-48 * bs, 1), "bt-bi"),
                )
            )
            parts.append('<g transform="translate(268,530)"><g class="cy bt-o1" opacity="0"><circle r="13" fill="url(#bubFill)" stroke="#fde68a" stroke-width="2"/></g></g>')
            parts.append('<g transform="translate(268,430)"><g class="cy bt-o2" opacity="0"><circle r="13" fill="url(#bubFill)" stroke="#7dd3fc" stroke-width="2"/></g></g>')
            parts.append('<g transform="translate(130,486)"><g class="cy bt-cl" opacity="0"><use href="#bClash" transform="scale(.98)"/></g></g>')

        elif fight_mode == "barrier_boink":
            parts.append(self._sprite_cycle_boy(sang_strip, 90 * bs, 104 * bs, 130, 148, "bk-s", aura_prefix="auY"))
            parts.append('<g transform="translate(130,418)"><g class="cy bk-wall"><use href="#bHexWall"/></g></g>')
            parts.append(self._sprite_cycle_boy(("ill_f2", "ill_f3", "illidan_recoil", "ill_f4"), 98 * bs, 102 * bs, 198, 224, "bk-i", aura_prefix="auG"))
            parts.append(self._sprite_cycle_boy(("veg_f2", "veg_f3", "vegeta_recoil", "veg_f1"), 90 * bs, 104 * bs, 64, 650, "bk-v", aura_prefix="auP"))
            parts.append('<g transform="translate(128,448)"><g class="cy bk-h1" opacity="0"><use href="#bMiniBoom" transform="scale(1.4)"/></g></g>')
            parts.append('<g transform="translate(134,388)"><g class="cy bk-h2" opacity="0"><use href="#bMiniBoom" transform="scale(1.4)"/></g></g>')
            parts.append('<g transform="translate(94,424)"><g class="cy bk-st1" opacity="0"><use href="#st" fill="#fde047" transform="scale(1.2)"/></g></g>')
            parts.append('<g transform="translate(166,408)"><g class="cy bk-st2" opacity="0"><use href="#st" fill="#f5d0fe" transform="scale(1.1)"/></g></g>')
            parts.append('<rect class="cy bk-fls" x="0" y="0" width="260" height="760" fill="#fde68a" opacity="0"/>')

        elif fight_mode == "night_spar":
            parts.append('<g transform="translate(130,390)"><g class="cy ns-spd" opacity="0"><use href="#bSpeedLines"/></g></g>')
            parts.append(self._ghost_boy("veg_f3", 86 * bs, 98 * bs, 58, 666, "ns-vg"))
            parts.append(self._ghost_boy("ill_f3", 94 * bs, 98 * bs, 202, 276, "ns-ig"))
            parts.append(self._ghost_boy("sang_f3", 88 * bs, 102 * bs, 58, 174, "ns-sg"))
            parts.append(self._sprite_cycle_boy(sang_strip, 90 * bs, 106 * bs, 58, 174, "ns-s", aura_prefix="auY"))
            parts.append(self._sprite_cycle_boy(ill_strip, 98 * bs, 102 * bs, 202, 276, "ns-i", aura_prefix="auG"))
            parts.append(self._sprite_cycle_boy(veg_strip, 90 * bs, 102 * bs, 58, 666, "ns-v", aura_prefix="auP"))
            parts.append('<g transform="translate(132,390)"><g class="cy ns-sl1" opacity="0"><use href="#bSlashArc"/></g></g>')
            parts.append('<g transform="translate(132,456)"><g class="cy ns-sl2" opacity="0"><use href="#bSlashGold"/></g></g>')
            parts.append('<g transform="translate(130,422)"><g class="cy ns-sl3" opacity="0"><use href="#bSlashPurp"/></g></g>')
            parts.append('<g transform="translate(132,412)"><g class="cy ns-cl" opacity="0"><use href="#bClash" transform="scale(1.1)"/></g></g>')

        else:
            parts.append(self._sprite_cycle_boy(sang_strip, 96 * bs, 110 * bs, 128, 300, "cf-s", aura_prefix="auY"))
            parts.append(self._sprite_cycle_boy(("ill_f4", "illidan_eyebeam", "ill_f1", "ill_f2"), 98 * bs, 100 * bs, 186, 514, "cf-i", aura_prefix="auG"))
            parts.append(self._sprite_cycle_boy(("veg_f4", "vegeta_beam", "veg_f3", "veg_f1"), 92 * bs, 104 * bs, 74, 678, "cf-v", aura_prefix="auP"))
            parts.append('<g transform="translate(78,568)"><g class="cy cf-fl1" opacity="0"><use href="#bHakai"/></g></g>')
            parts.append('<g transform="translate(182,424)"><g class="cy cf-fl2" opacity="0"><use href="#bFel"/></g></g>')
            parts.append('<g transform="translate(128,266)"><g class="cy cf-fl3" opacity="0"><use href="#bGold"/></g></g>')
            parts.append('<g transform="translate(78,196)"><g class="cy cf-fw1" opacity="0"><use href="#bFirework" transform="scale(1.1)"/></g></g>')
            parts.append('<g transform="translate(182,138)"><g class="cy cf-fw2" opacity="0"><use href="#bFirework" transform="scale(1.2)"/></g></g>')
            parts.append('<g transform="translate(128,88)"><g class="cy cf-fw3" opacity="0"><use href="#bFirework" transform="scale(1.3)"/></g></g>')
            parts.append('<g transform="translate(70,118)"><g class="cy cf-fw4" opacity="0"><use href="#bFirework" transform="scale(.9)"/></g></g>')

        return "".join(parts)

    def build_chat_svg(self, aid, size="small", fight="lively", quotes=True, clarity="balanced", chat_bg="subtle"):
        meta = self.scenes_by_id[aid]
        cfg = SIZE_PRESETS.get(size, SIZE_PRESETS["small"])
        cl = CLARITY_PRESETS.get(clarity, CLARITY_PRESETS["balanced"])
        cycle = CYCLE_SECONDS.get(fight, "5.2s")
        acycle = ACYCLE_SECONDS.get(fight, "0.26s")
        fight_css, boys_svg = build_fight_scene(meta["fightMode"], cfg["boy_scale"], self.sprites_meta, self.sprites_b64)
        base_css = '.af{animation-duration:var(--acycle,0.26s);animation-iteration-count:infinite;animation-timing-function:step-end}.af1{animation-name:af1}.af2{animation-name:af2}.af3{animation-name:af3}.tw-bg{animation:bgTw 4.5s ease-in-out infinite}.tw-bg2{animation:bgTw 5.8s ease-in-out -2.2s infinite}.fe-bg{animation:feBg 12s ease-in-out infinite}.q-l{animation:qFloat 4.6s ease-in-out infinite}@keyframes af1{0%{opacity:.92}33.3%,100%{opacity:0}}@keyframes af2{0%,33.2%{opacity:0}33.3%{opacity:.96}66.6%,100%{opacity:0}}@keyframes af3{0%,66.5%{opacity:0}66.6%{opacity:.92}100%{opacity:.92}}@keyframes bgTw{0%,100%{opacity:.16}50%{opacity:.62}}@keyframes feBg{0%{opacity:0;transform:translateY(-20px) rotate(-14deg)}22%{opacity:.6}100%{opacity:0;transform:translateY(58px) rotate(16deg)}}@keyframes qFloat{0%,100%{opacity:.88;transform:translateY(0)}50%{opacity:1;transform:translateY(-3px)}}@media(prefers-reduced-motion:reduce){.af,.tw-bg,.tw-bg2,.fe-bg,.q-l{animation:none}.af2,.af3{opacity:0}}'

        q_svg = ""
        qpair = ASSIST_QUOTES.get(aid)
        if quotes and qpair and qpair[0]:
            lq = qpair[0]
            q_svg = render_quote_pill(lq[0], lq[1], 128, 42, min_x=8.0, max_x=252.0, cls="q-l")

        bg_op = CHAT_BG_OPACITY.get(chat_bg)
        bg_layer = ""
        if bg_op is not None and self.chat_bg_b64:
            bg_layer = (
                '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1280 720" preserveAspectRatio="xMaxYMid slice">'
                f'<image x="0" y="0" width="1280" height="720" opacity="{bg_op}" href="data:image/webp;base64,{self.chat_bg_b64}"/>'
                "</svg>"
            )

        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"{CHAT_DEFS}<style>{base_css}{fight_css}</style>"
            f"{bg_layer}"
            '<rect width="100%" height="100%" fill="url(#glowGoldTL)"/>'
            '<rect width="100%" height="100%" fill="url(#glowFelML)"/>'
            '<rect width="100%" height="100%" fill="url(#glowPurpBL)"/>'
            '<rect width="100%" height="100%" fill="url(#glowBlueR)"/>'
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1280 800" preserveAspectRatio="none">'
            '<rect x="2" y="0" width="1.5" height="800" fill="url(#edgeL)"/>'
            '<rect x="1276.5" y="0" width="1.5" height="800" fill="url(#edgeR)"/>'
            "</svg>"
            '<svg x="88%" y="0%" width="12%" height="100%" viewBox="0 0 140 800" preserveAspectRatio="xMaxYMid meet">'
            '<g transform="translate(86,144)"><use class="tw-bg" href="#st" fill="#dbeafe" transform="scale(.52)"/></g>'
            '<g transform="translate(114,336)"><use class="tw-bg2" href="#st" fill="#fde68a" transform="scale(.42)"/></g>'
            '<g transform="translate(78,544)"><use class="tw-bg" href="#st" fill="#7dd3fc" transform="scale(.46)"/></g>'
            "</svg>"
            '<svg x="0%" y="3%" width="23%" height="92%" viewBox="0 0 260 760" preserveAspectRatio="xMinYMid meet">'
            f'<g id="boysArena" opacity="{cl["boys"]}" style="--cycle:{cycle};--acycle:{acycle}">'
            '<g transform="translate(28,96)"><g class="fe-bg"><use href="#fe"/></g></g>'
            f"{boys_svg}{q_svg}</g></svg></svg>"
        )

    def _twin_image_node(self, b64, dw, dh, ax, ay, cls, aura_id, flip=False):
        img = f'<image x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" width="{dw}" height="{dh}" href="data:image/webp;base64,{b64}"/>'
        if flip:
            img = f'<g transform="scale(-1,1)">{img}</g>'
        return (
            f'<ellipse cx="{ax}" cy="{round(ay - dh * 0.48, 1)}" rx="{round(dw * 0.62, 1)}" ry="{round(dh * 0.52, 1)}" fill="url(#{aura_id})"/>'
            f'<g transform="translate({ax},{ay})"><g class="{cls}">{img}</g></g>'
        )

    def _resolve_gimi_mode(self, aid, gimi_mode):
        gimi_mode = GIMI_LEGACY_MAP.get(gimi_mode, gimi_mode)
        if gimi_mode in ("coder_life", "roam_tour", "chibi_squad", "boba_juggle", "ribbon_referee", "ribbon_patrol", "night_cozy", "ship_party", "duo"):
            return gimi_mode
        return GIMI_AUTO_MAP.get(aid, "coder_life")

    def build_chatcol_svg(self, aid, size="small", layout="split", quotes=True, clarity="balanced", gimi_mode="auto", gimi_side="right"):
        eff_mode = self._resolve_gimi_mode(aid, gimi_mode)
        if eff_mode != "duo":
            cfg = SIZE_PRESETS.get(size, SIZE_PRESETS["small"])
            cl = CLARITY_PRESETS.get(clarity, CLARITY_PRESETS["balanced"])
            g_css, g_body, qx, qy = build_gimi_scene(eff_mode, cfg, self.gimi_meta, self.gimi_b64, side=gimi_side)
            q_svg = ""
            rq = GIMI_MODE_QUOTES.get(eff_mode)
            if quotes and rq:
                q_svg = render_quote_pill(rq[0], rq[1], qx, qy, min_x=8.0, max_x=856.0, cls="q-t")
            return (
                '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
                f"<defs>{GIMI_DEFS}</defs><style>{TWINS_CSS}{g_css}</style>"
                '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 864 800" preserveAspectRatio="xMidYMax meet">'
                f'<g opacity="{cl["twins"]}" style="--gcycle:16.0s">{g_body}{q_svg}</g>'
                "</svg></svg>"
            )

        meta = self.scenes_by_id[aid]
        cfg = SIZE_PRESETS.get(size, SIZE_PRESETS["small"])
        cl = CLARITY_PRESETS.get(clarity, CLARITY_PRESETS["balanced"])
        tw_cy = 696 if meta["waistUp"] else 712
        parts = []
        q_anchor_x = 788.0
        q_top_y = tw_cy - 92.0

        if meta.get("splitCapable"):
            anti_b64 = self._read_b64(f"{aid}_anti.webp")
            gemi_b64 = self._read_b64(f"{aid}_gemi.webp")
            anti_flip = aid in ANTI_FLIP_IDS
            gemi_flip = aid in GEMI_FLIP_IDS

            if layout == "split":
                aw, ah = fit_dim(meta["antiSize"], cfg["single_w"], cfg["single_h"])
                gw, gh = fit_dim(meta["gemiSize"], cfg["single_w"], cfg["single_h"])
                lx, rx = 76.0, 788.0
                parts.append(self._twin_image_node(anti_b64, aw, ah, lx, tw_cy, "tw-calm", "auraTwinL", flip=anti_flip))
                parts.append(self._twin_image_node(gemi_b64, gw, gh, rx, tw_cy, "tw-calm-alt", "auraTwinR", flip=gemi_flip))
                q_anchor_x = rx
                q_top_y = tw_cy - gh
            else:
                sw = cfg["duo_w"] * 0.56
                sh = cfg["duo_h"] * 1.05
                aw, ah = fit_dim(meta["antiSize"], sw, sh)
                gw, gh = fit_dim(meta["gemiSize"], sw, sh)
                gap = round(min(aw, gw) * 0.08, 1)
                total_w = aw + gap + gw
                base_x = 24.0 if layout == "left" else 840.0 - total_w
                anti_x = round(base_x + aw * 0.5, 1)
                gemi_x = round(base_x + aw + gap + gw * 0.5, 1)
                parts.append(self._twin_image_node(anti_b64, aw, ah, anti_x, tw_cy, "tw-calm", "auraTwinL", flip=anti_flip))
                parts.append(self._twin_image_node(gemi_b64, gw, gh, gemi_x, tw_cy, "tw-calm-alt", "auraTwinR", flip=gemi_flip))
                q_anchor_x = gemi_x
                q_top_y = tw_cy - max(ah, gh)
        else:
            duo_b64 = self._read_b64(f"{aid}.webp")
            dw, dh = fit_dim(meta["twinsSize"], cfg["duo_w"], cfg["duo_h"])
            ax = round(dw * 0.5 + 24, 1) if layout == "left" else round(864.0 - dw * 0.5 - 24, 1)
            q_anchor_x = ax
            q_top_y = tw_cy - dh
            parts.append(self._twin_image_node(duo_b64, dw, dh, ax, tw_cy, "tw-calm", "auraTwinR", flip=(aid == "a08")))

        q_svg = ""
        qpair = ASSIST_QUOTES.get(aid)
        if quotes and qpair and qpair[1]:
            rq = qpair[1]
            q_svg = render_quote_pill(rq[0], rq[1], q_anchor_x, q_top_y, min_x=8.0, max_x=856.0, cls="q-t")

        body = "".join(parts)
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"{TWINS_DEFS}<style>{TWINS_CSS}</style>"
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 864 800" preserveAspectRatio="xMidYMax meet">'
            f'<g opacity="{cl["twins"]}">{body}{q_svg}</g>'
            "</svg></svg>"
        )

    def build_home_svg(self, aid, gimi_mode="auto"):
        if self._resolve_gimi_mode(aid, gimi_mode) == "duo":
            return self._build_home_duo_svg(aid)
        gk = GIMI_HOME_POSE.get(aid, "gimi_coder")
        gw, gh = fit_dim(self.gimi_meta[gk], 210.0, 210.0)
        flip = gk == "gimi_aha"
        node = self._twin_image_node(self.gimi_b64[gk], gw, gh, 550.0, 276.0, "tw-calm", "gAuraCyan", flip=flip)
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"<defs>{GIMI_DEFS}</defs><style>{TWINS_CSS}</style>"
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1100 620" preserveAspectRatio="xMidYMin meet">'
            f"{node}</svg></svg>"
        )
    def _build_home_duo_svg(self, aid):
        meta = self.scenes_by_id[aid]
        if meta.get("splitCapable"):
            anti_b64 = self._read_b64(f"{aid}_anti.webp")
            gemi_b64 = self._read_b64(f"{aid}_gemi.webp")
            aw, ah = fit_dim(meta["antiSize"], 142.0, 200.0)
            gw, gh = fit_dim(meta["gemiSize"], 142.0, 200.0)
            anti_node = self._twin_image_node(anti_b64, aw, ah, 468.0, 276.0, "tw-calm", "auraTwinL", flip=(aid in ANTI_FLIP_IDS))
            gemi_node = self._twin_image_node(gemi_b64, gw, gh, 632.0, 276.0, "tw-calm-alt", "auraTwinR", flip=(aid in GEMI_FLIP_IDS))
            inner = anti_node + gemi_node
        else:
            tw_b64 = self._read_b64(f"{aid}.webp")
            tw_w, tw_h = fit_dim(meta["twinsSize"], 248.0, 214.0)
            inner = self._twin_image_node(tw_b64, tw_w, tw_h, 550.0, 276.0, "tw-calm", "auraTwinR", flip=(aid == "a08"))
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"{TWINS_DEFS}<style>{TWINS_CSS}</style>"
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1100 620" preserveAspectRatio="xMidYMin meet">'
            f"{inner}</svg></svg>"
        )

    def render_live_svgs(self, static_default=False):
        with self.lock:
            chat_gimi = self.state.get("chatGimi", "off")
            chat_svg = self.build_chat_svg(
                self.state["chatScene"],
                self.state["size"],
                self.state["fight"],
                self.state["quotes"],
                self.state["clarity"],
                self.state["chatBg"],
            )
            eff_mode = "duo" if chat_gimi == "duo" else self.state["gimiMode"]
            eff_side = chat_gimi if chat_gimi in ("left", "right") else self.state["gimiSide"]
            use_cosmic_home = self.home_bg_exists and self._resolve_gimi_mode(self.state["homeScene"], eff_mode) != "duo"
            if static_default:
                self._atomic_write_svg("live-chat.svg", chat_svg)
                chatcol_src = None
                if chat_gimi != "off":
                    chatcol_svg = self.build_chatcol_svg(
                        self.state["chatScene"],
                        self.state["size"],
                        self.state["twinsLayout"],
                        self.state["quotes"],
                        self.state["clarity"],
                        eff_mode,
                        eff_side,
                    )
                    self._atomic_write_svg("live-chatcol.svg", chatcol_svg)
                    chatcol_src = "assets/assistant/live-chatcol.svg"
                if not use_cosmic_home:
                    home_svg = self.build_home_svg(self.state["homeScene"], eff_mode)
                    self._atomic_write_svg("live-home.svg", home_svg)
                home_src = "assets/assistant/home-bg.webp" if use_cosmic_home else "assets/assistant/live-home.svg"
                self._atomic_write_theme_json(
                    home_src,
                    "assets/assistant/live-chat.svg",
                    chatcol_src,
                )
            else:
                rev = max(max(0, int(self.state.get("rev", 0))) + 1, int(time.time() * 1000))
                self.state["rev"] = rev
                self._save_state()
                os.makedirs(self.live_dir, exist_ok=True)
                chat_rel = f"live/chat-{rev}.svg"
                self._atomic_write_svg(chat_rel, chat_svg)
                chatcol_src = None
                if chat_gimi != "off":
                    chatcol_svg = self.build_chatcol_svg(
                        self.state["chatScene"],
                        self.state["size"],
                        self.state["twinsLayout"],
                        self.state["quotes"],
                        self.state["clarity"],
                        eff_mode,
                        eff_side,
                    )
                    chatcol_rel = f"live/chatcol-{rev}.svg"
                    self._atomic_write_svg(chatcol_rel, chatcol_svg)
                    chatcol_src = f"assets/assistant/{chatcol_rel}"
                if not use_cosmic_home:
                    home_svg = self.build_home_svg(self.state["homeScene"], eff_mode)
                    home_rel = f"live/home-{rev}.svg"
                    self._atomic_write_svg(home_rel, home_svg)
                    home_src = f"assets/assistant/{home_rel}"
                else:
                    home_src = "assets/assistant/home-bg.webp"
                self._atomic_write_theme_json(
                    home_src,
                    f"assets/assistant/{chat_rel}",
                    chatcol_src,
                )
                self._prune_live_svgs(keep_rev=rev)

    def stats_payload(self, active_conv_id=""):
        target_conv = self.state.get("selectedConvId") or active_conv_id or ""
        snap = self.stats_engine.snapshot(target_conv)
        with self.lock:
            return {
                "stats": snap,
                "config": {
                    "chatScene": self.state["chatScene"],
                    "homeScene": self.state["homeScene"],
                    "filter": self.state["filter"],
                    "fight": self.state["fight"],
                    "gimiMode": self.state["gimiMode"],
                    "gimiSide": self.state["gimiSide"],
                    "chatGimi": self.state["chatGimi"],
                    "chatBg": self.state["chatBg"],
                    "twinsLayout": self.state["twinsLayout"],
                    "clarity": self.state["clarity"],
                    "size": self.state["size"],
                    "quotes": self.state["quotes"],
                    "intervalMinutes": self.state["intervalMinutes"],
                    "lastShuffleTs": self.state["lastShuffleTs"],
                    "hearts": self.state["hearts"],
                    "selectedConvId": self.state["selectedConvId"],
                    "valueTab": self.state["valueTab"],
                    "quotaTab": self.state["quotaTab"],
                },
                "reaction": self.last_reaction,
                "serverNowTs": time.time(),
            }

    def stage_sprites_payload(self):
        return {
            "sprites": {k: self.gimi_b64[k] for k in STAGE_POSE_KEYS if k in self.gimi_b64},
            "dims": {k: self.gimi_meta[k] for k in STAGE_POSE_KEYS if k in self.gimi_meta},
        }

    def state_payload(self, active_conv_id=""):
        with self.lock:
            target_conv = self.state.get("selectedConvId") or active_conv_id or ""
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
                "gimiMode": self.state["gimiMode"],
                "gimiSide": self.state["gimiSide"],
                "chatGimi": self.state["chatGimi"],
                "chatBg": self.state["chatBg"],
                "twinsLayout": self.state["twinsLayout"],
                "clarity": self.state["clarity"],
                "size": self.state["size"],
                "quotes": self.state["quotes"],
                "intervalMinutes": self.state["intervalMinutes"],
                "lastShuffleTs": self.state["lastShuffleTs"],
                "hearts": self.state["hearts"],
                "selectedConvId": self.state["selectedConvId"],
                "valueTab": self.state["valueTab"],
                "quotaTab": self.state["quotaTab"],
                "stats": self.stats_engine.snapshot(target_conv),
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

    def set_config(
        self,
        filter_val=None,
        fight=None,
        gimi_mode=None,
        gimi_side=None,
        chat_gimi=None,
        chat_bg=None,
        twins_layout=None,
        clarity=None,
        size=None,
        quotes=None,
        interval_minutes=None,
        selected_conv_id=None,
        value_tab=None,
        quota_tab=None,
    ):
        with self.lock:
            visual_changed = False
            if filter_val in ("all", "brawl", "breakup"):
                self.state["filter"] = filter_val
                pool = self._pool()
                if self.state["chatScene"] not in pool:
                    self.state["chatScene"] = pool[0]
                if self.state["homeScene"] not in pool:
                    self.state["homeScene"] = pool[1 % len(pool)]
                visual_changed = True
            if fight in CYCLE_SECONDS:
                self.state["fight"] = fight
                visual_changed = True
            if chat_gimi in ("off", "right", "left", "duo"):
                self.state["chatGimi"] = chat_gimi
                if chat_gimi in ("right", "left"):
                    self.state["gimiSide"] = chat_gimi
                visual_changed = True
            gimi_mode = GIMI_LEGACY_MAP.get(gimi_mode, gimi_mode)
            if gimi_mode in GIMI_VALID_MODES:
                self.state["gimiMode"] = gimi_mode
                if self.state.get("chatGimi", "off") != "off":
                    visual_changed = True
            if gimi_side in ("right", "left"):
                self.state["gimiSide"] = gimi_side
                if self.state.get("chatGimi", "off") != "off":
                    visual_changed = True
            if chat_bg in CHAT_BG_OPACITY:
                self.state["chatBg"] = chat_bg
                visual_changed = True
            if twins_layout in ("split", "right", "left"):
                self.state["twinsLayout"] = twins_layout
                visual_changed = True
            if clarity in CLARITY_PRESETS:
                self.state["clarity"] = clarity
                visual_changed = True
            if size in SIZE_PRESETS:
                self.state["size"] = size
                visual_changed = True
            if quotes is not None:
                self.state["quotes"] = bool(quotes)
                visual_changed = True
            if interval_minutes is not None:
                try:
                    iv = int(interval_minutes)
                    if iv in (0, 5, 15, 30):
                        self.state["intervalMinutes"] = iv
                        self.state["lastShuffleTs"] = time.time()
                except Exception:
                    pass
            if selected_conv_id is not None and isinstance(selected_conv_id, str):
                self.state["selectedConvId"] = selected_conv_id
            if value_tab in ("auto", "gemini", "claude"):
                self.state["valueTab"] = value_tab
            if quota_tab in ("gemini", "claude"):
                self.state["quotaTab"] = quota_tab
            self._save_state()
            if visual_changed:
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

    def _tool_result(self, text, active_conv_id=""):
        return {
            "content": [{"type": "text", "text": text}],
            "structuredContent": self.state_payload(active_conv_id=active_conv_id),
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
                    "serverInfo": {"name": "pantheon-assistant", "version": "22.0.0"},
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
                    "description": "Open the unified Pantheon Assistant panel: full-height Solo Gimi interactive stage + live Context/Cost/Quota stats, cosmic Gimi Home/Chat background, and far-left Vegeta, Illidan & Sanguinius anime brawls.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {
                        "ui": {"resourceUri": APP_URI},
                        "com.google.antigravity/ui": {
                            "entrypoints": [
                                {"type": "aux_pane", "title": "Pantheon Assistant", "hideFloatingComposer": True},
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
                    "description": "Update pool filter, fight intensity, twin layout (split/right/left), clarity preset, size, quotes toggle, or auto-shuffle interval.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "filter": {"type": "string", "enum": ["all", "brawl", "breakup"]},
                            "fight": {"type": "string", "enum": ["chill", "lively", "chaos"]},
                            "gimiMode": {"type": "string", "enum": ["auto", "coder_life", "roam_tour", "chibi_squad", "boba_juggle", "ribbon_referee", "ribbon_patrol", "night_cozy", "ship_party", "duo", "holo_coder", "roamer", "familiars", "conductor"]},
                            "gimiSide": {"type": "string", "enum": ["right", "left"]},
                            "chatGimi": {"type": "string", "enum": ["off", "right", "left", "duo"]},
                            "chatBg": {"type": "string", "enum": ["off", "subtle", "balanced", "vivid"]},
                            "twinsLayout": {"type": "string", "enum": ["split", "right", "left"]},
                            "clarity": {"type": "string", "enum": ["subtle", "balanced", "vivid"]},
                            "size": {"type": "string", "enum": ["micro", "tiny", "small", "medium"]},
                            "quotes": {"type": "boolean"},
                            "intervalMinutes": {"type": "integer", "enum": [0, 5, 15, 30]},
                            "selectedConvId": {"type": "string"},
                            "valueTab": {"type": "string", "enum": ["auto", "gemini", "claude"]},
                            "quotaTab": {"type": "string", "enum": ["gemini", "claude"]},
                        },
                    },
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "get_assistant_stats",
                    "title": "Get Assistant Live Stats",
                    "description": "Fetch live Context, API-equivalent value, Model Quotas, and compact companion config.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "get_gimi_stage_sprites",
                    "title": "Get Gimi Stage Sprites",
                    "description": "Fetch the 12 full-height Solo Gimi poses for the interactive stage.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "pet_gimi",
                    "title": "Pet Gimi",
                    "description": "Increment Gimi's heart counter and return a reaction line.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "refresh_quotas",
                    "title": "Refresh Model Quotas",
                    "description": "Refresh model quota usage from agy usage --json.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
            ]
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}

        if method == "tools/call":
            tname = params.get("name")
            targs = params.get("arguments") or {}
            active_conv = targs.get("conversationId") or ""
            if tname == "open_assistant_deck":
                cur = self.scenes_by_id[self.state["chatScene"]]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Pantheon Assistant ready. Active: #{cur['num']} {cur['title']} "
                        f"(fight={self.state['fight']}, gimi={self.state['gimiMode']}, clarity={self.state['clarity']}, size={self.state['size']}).",
                        active_conv_id=active_conv,
                    ),
                }
            if tname == "get_assistant_state":
                return {"jsonrpc": "2.0", "id": req_id, "result": self._tool_result("Assistant state loaded.", active_conv_id=active_conv)}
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
            if tname == "get_assistant_stats":
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": "Stats loaded."}],
                        "structuredContent": self.stats_payload(active_conv_id=active_conv),
                    },
                }
            if tname == "get_gimi_stage_sprites":
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": "Stage sprites loaded."}],
                        "structuredContent": self.stage_sprites_payload(),
                    },
                }
            if tname == "pet_gimi":
                with self.lock:
                    self.state["hearts"] += 1
                    self.last_reaction = random.choice(PET_REACTIONS)
                    self._save_state()
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Petted Gimi! Hearts: {self.state['hearts']}"}],
                        "structuredContent": self.stats_payload(active_conv_id=active_conv),
                    },
                }
            if tname == "refresh_quotas":
                self.stats_engine.refresh_quotas()
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": "Quotas refreshed."}],
                        "structuredContent": self.stats_payload(active_conv_id=active_conv),
                    },
                }
            if tname == "set_assistant_config":
                self.set_config(
                    filter_val=targs.get("filter"),
                    fight=targs.get("fight"),
                    gimi_mode=targs.get("gimiMode"),
                    gimi_side=targs.get("gimiSide"),
                    chat_gimi=targs.get("chatGimi"),
                    chat_bg=targs.get("chatBg"),
                    twins_layout=targs.get("twinsLayout"),
                    clarity=targs.get("clarity"),
                    size=targs.get("size"),
                    quotes=targs.get("quotes"),
                    interval_minutes=targs.get("intervalMinutes"),
                    selected_conv_id=targs.get("selectedConvId"),
                    value_tab=targs.get("valueTab"),
                    quota_tab=targs.get("quotaTab"),
                )
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Updated Assistant config: filter={self.state['filter']}, fight={self.state['fight']}, "
                        f"gimi={self.state['gimiMode']}, inputGimi={self.state['chatGimi']}, chatBg={self.state['chatBg']}, "
                        f"clarity={self.state['clarity']}, size={self.state['size']}, "
                        f"quotes={self.state['quotes']}, timer={self.state['intervalMinutes']}m",
                        active_conv_id=active_conv,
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
    parser.add_argument("--no-timer", action="store_true")
    args = parser.parse_args()

    srv = AssistantDeckServer(args.plugin_root, args.data_dir, static_default=args.render_once)
    if args.render_once:
        sys.stderr.write("Rendered Assistant live-chat.svg, live-chatcol.svg, live-home.svg, and themes/pantheon-assistant.json\n")
        return

    if not args.no_timer:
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
