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
)

CLARITY_PRESETS = {
    "subtle": {"twins": 0.72, "boys": 0.42},
    "balanced": {"twins": 0.85, "boys": 0.52},
    "vivid": {"twins": 0.98, "boys": 0.65},
}

SIZE_PRESETS = {
    "micro": {"single_w": 82.0, "single_h": 96.0, "duo_w": 112.0, "duo_h": 86.0, "boy_scale": 0.72},
    "tiny": {"single_w": 102.0, "single_h": 118.0, "duo_w": 138.0, "duo_h": 106.0, "boy_scale": 0.86},
    "small": {"single_w": 126.0, "single_h": 144.0, "duo_w": 172.0, "duo_h": 132.0, "boy_scale": 1.02},
    "medium": {"single_w": 154.0, "single_h": 176.0, "duo_w": 210.0, "duo_h": 162.0, "boy_scale": 1.20},
}

CYCLE_SECONDS = {
    "chill": "15.5s",
    "lively": "9.6s",
    "chaos": "6.0s",
}

ASSIST_QUOTES = {
    "a01": (("Z-Vanish! Out of my way!", "#c084fc"), ("Ignore them—your code looks great!", "#7dd3fc")),
    "a02": (("Beam struggle! Don't blink!", "#34d399"), ("Noted! Ready when you are.", "#7dd3fc")),
    "a03": (("Try slicing this Hakai barrage!", "#c084fc"), ("All checks green—nice work!", "#7dd3fc")),
    "a04": (("Solar dive incoming! Brace!", "#fbbf24"), ("Boba break? You earned it!", "#7dd3fc")),
    "a05": (("Hey! Let me out of this bubble!", "#c084fc"), ("Shhh! Dev is coding!", "#a78bfa")),
    "a06": (("A hex barrier?! BOING!", "#34d399"), ("Boys, please—we're shipping!", "#7dd3fc")),
    "a07": (("Afterimage round two, Saiyan!", "#34d399"), ("Take your time—late-night focus.", "#7dd3fc")),
    "a08": (("Sky-flares! Truce until next PR.", "#fbbf24"), ("Build passed! High five!", "#7dd3fc")),
}

CHAT_DEFS = (
    "<defs>"
    '<radialGradient id="glowGoldTL" cx="0%" cy="6%" r="28%">'
    '<stop offset="0%" stop-color="#d97706" stop-opacity="0.16"/>'
    '<stop offset="48%" stop-color="#991b1b" stop-opacity="0.08"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="glowFelML" cx="4%" cy="50%" r="28%">'
    '<stop offset="0%" stop-color="#10b981" stop-opacity="0.15"/>'
    '<stop offset="55%" stop-color="#059669" stop-opacity="0.06"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="glowPurpBL" cx="6%" cy="88%" r="28%">'
    '<stop offset="0%" stop-color="#9333ea" stop-opacity="0.18"/>'
    '<stop offset="52%" stop-color="#581c87" stop-opacity="0.08"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="glowBlueR" cx="96%" cy="52%" r="26%">'
    '<stop offset="0%" stop-color="#2563eb" stop-opacity="0.14"/>'
    '<stop offset="52%" stop-color="#38bdf8" stop-opacity="0.06"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="auraArena" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#a855f7" stop-opacity="0.18"/>'
    '<stop offset="55%" stop-color="#10b981" stop-opacity="0.1"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="coreClash" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#ffffff" stop-opacity="0.98"/>'
    '<stop offset="28%" stop-color="#fde047" stop-opacity="0.9"/>'
    '<stop offset="56%" stop-color="#c084fc" stop-opacity="0.65"/>'
    '<stop offset="82%" stop-color="#10b981" stop-opacity="0.35"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="bubFill" cx="34%" cy="30%" r="65%">'
    '<stop offset="0%" stop-color="#e0f2fe" stop-opacity="0.34"/>'
    '<stop offset="55%" stop-color="#a78bfa" stop-opacity="0.18"/>'
    '<stop offset="100%" stop-color="#fde68a" stop-opacity="0.26"/></radialGradient>'
    '<radialGradient id="domePurp" cx="50%" cy="80%" r="65%">'
    '<stop offset="0%" stop-color="#f5d0fe" stop-opacity="0.72"/>'
    '<stop offset="48%" stop-color="#a855f7" stop-opacity="0.42"/>'
    '<stop offset="100%" stop-color="#581c87" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="beamUp" x1="0" y1="1" x2="0" y2="0">'
    '<stop offset="0%" stop-color="#f5d0fe" stop-opacity="0.96"/>'
    '<stop offset="48%" stop-color="#a855f7" stop-opacity="0.78"/>'
    '<stop offset="100%" stop-color="#9333ea" stop-opacity="0.4"/></linearGradient>'
    '<linearGradient id="beamDown" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#d1fae5" stop-opacity="0.96"/>'
    '<stop offset="48%" stop-color="#10b981" stop-opacity="0.78"/>'
    '<stop offset="100%" stop-color="#059669" stop-opacity="0.4"/></linearGradient>'
    '<linearGradient id="cometGold" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#f59e0b" stop-opacity="0"/>'
    '<stop offset="55%" stop-color="#fbbf24" stop-opacity="0.62"/>'
    '<stop offset="100%" stop-color="#fef9c3" stop-opacity="0.95"/></linearGradient>'
    '<linearGradient id="edgeL" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#f59e0b" stop-opacity="0"/>'
    '<stop offset="30%" stop-color="#fbbf24" stop-opacity="0.22"/>'
    '<stop offset="58%" stop-color="#10b981" stop-opacity="0.22"/>'
    '<stop offset="84%" stop-color="#a855f7" stop-opacity="0.22"/>'
    '<stop offset="100%" stop-color="#9333ea" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="edgeR" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0"/>'
    '<stop offset="45%" stop-color="#7dd3fc" stop-opacity="0.18"/>'
    '<stop offset="100%" stop-color="#6366f1" stop-opacity="0"/></linearGradient>'
    '<g id="st"><path d="M0-10C1.2-2.4 2.4-1.2 10 0C2.4 1.2 1.2 2.4 0 10C-1.2 2.4-2.4 1.2-10 0C-2.4-1.2-1.2-2.4 0-10Z"/></g>'
    '<g id="fe"><path d="M0-11C3.2-6 4.2-1 1 8.5L0 12C-1 6-3.2 1-2-5.5C-1-8 0-11 0-11Z" fill="#fde68a" fill-opacity="0.78"/></g>'
    '<g id="bClash">'
    '<circle r="34" fill="url(#coreClash)"/>'
    '<circle r="28" fill="none" stroke="#fef08a" stroke-width="2.4" stroke-opacity="0.9"/>'
    '<circle r="18" fill="none" stroke="#34d399" stroke-width="2" stroke-opacity="0.88"/>'
    '<path d="M-30-24L30 24M30-24L-30 24M0-34L0 34M-34 0L34 0" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>'
    '<path d="M-24-20L24 20M24-20L-24 20" stroke="#f59e0b" stroke-width="5" stroke-opacity="0.48" stroke-linecap="round"/>'
    '<use href="#st" fill="#ffffff" transform="scale(1.6)"/>'
    "</g>"
    '<g id="bMiniBoom">'
    '<circle r="16" fill="#fef08a" fill-opacity="0.4"/>'
    '<circle r="12" fill="none" stroke="#34d399" stroke-width="2" stroke-opacity="0.9"/>'
    '<path d="M-14-12L14 12M14-12L-14 12" stroke="#f5d0fe" stroke-width="2" stroke-linecap="round"/>'
    '<use href="#st" fill="#ffffff" transform="scale(.85)"/>'
    "</g>"
    '<g id="bHakai">'
    '<circle r="11" fill="#9333ea" fill-opacity="0.64"/>'
    '<circle r="5.4" fill="#f5d0fe"/>'
    '<path d="M-14-6L-6-2L-9 6M5-7L12-2L7 7" fill="none" stroke="#e9d5ff" stroke-width="1.4" stroke-linecap="round"/>'
    "</g>"
    '<g id="bFel">'
    '<path d="M-12-16C8-10 14-2 14 0C14 2 8 10 -12 16C-2 6 0 2 0 0C0-2-2-6-12-16Z" fill="#34d399" fill-opacity="0.92"/>'
    '<path d="M-5-10C5-5 9-1 9 0C9 1 5 5 -5 10C0 4 2 1 2 0C2-1 0-4-5-10Z" fill="#d1fae5"/>'
    "</g>"
    '<g id="bGold">'
    '<path d="M-12-16C8-10 14-2 14 0C14 2 8 10 -12 16C-2 6 0 2 0 0C0-2-2-6-12-16Z" fill="#f59e0b" fill-opacity="0.92"/>'
    '<path d="M-5-10C5-5 9-1 9 0C9 1 5 5 -5 10C0 4 2 1 2 0C2-1 0-4-5-10Z" fill="#fef9c3"/>'
    "</g>"
    '<g id="bSlashArc">'
    '<path d="M-44-18Q0-42 46-6" fill="none" stroke="#34d399" stroke-width="4.2" stroke-linecap="round"/>'
    '<path d="M-38-14Q0-34 40-4" fill="none" stroke="#ecfdf5" stroke-width="1.8" stroke-linecap="round"/>'
    "</g>"
    '<g id="bSlashGold">'
    '<path d="M-42 14Q2-30 44-12" fill="none" stroke="#f59e0b" stroke-width="4" stroke-linecap="round"/>'
    '<path d="M-36 12Q2-22 38-8" fill="none" stroke="#fef9c3" stroke-width="1.6" stroke-linecap="round"/>'
    "</g>"
    '<g id="bHexWall">'
    '<polygon points="-86,-20 0,-36 86,-20 86,20 0,36 -86,20" fill="#a78bfa" fill-opacity="0.16" stroke="#fde68a" stroke-width="2.2" stroke-opacity="0.9"/>'
    '<polygon points="-66,-12 0,-24 66,-12 66,12 0,24 -66,12" fill="none" stroke="#c084fc" stroke-width="1.4" stroke-opacity="0.82"/>'
    '<path d="M-46-18L-46 18M0-24L0 24M46-18L46 18" stroke="#fde68a" stroke-opacity="0.45" stroke-width="1.1"/>'
    "</g>"
    '<g id="bZFlash">'
    '<path d="M-2-36L2-36L4 0L2 36L-2 36L-4 0Z" fill="#e9d5ff" fill-opacity="0.92"/>'
    '<path d="M-22 0L22 0" stroke="#c084fc" stroke-width="2.2" stroke-linecap="round"/>'
    "</g>"
    "</defs>"
)

CHAT_CSS = (
    ".cy{animation-duration:var(--cycle,9.6s);animation-iteration-count:infinite;animation-timing-function:ease-in-out}"
    ".tw-bg{animation:bgTw 4.5s ease-in-out infinite}"
    ".tw-bg2{animation:bgTw 5.8s ease-in-out -2.2s infinite}"
    ".fe-bg{animation:feBg 14s ease-in-out infinite}"
    ".q-l{animation:qFloat 5s ease-in-out infinite}"
    ".br-v-mv{animation-name:brVMv}"
    ".br-i-mv{animation-name:brIMv}"
    ".br-s-mv{animation-name:brSMv}"
    ".br-v-p0{animation-name:brVP0}"
    ".br-v-p1{animation-name:brVP1}"
    ".br-v-p2{animation-name:brVP2}"
    ".br-i-p0{animation-name:brIP0}"
    ".br-i-p1{animation-name:brIP1}"
    ".br-s-p0{animation-name:brSP0}"
    ".br-s-p1{animation-name:brSP1}"
    ".br-zf1{animation-name:brZf1}"
    ".br-zf2{animation-name:brZf2}"
    ".br-cl1{animation-name:brCl1}"
    ".br-ring{animation-name:brRing}"
    ".bm-core{animation-name:bmCore}"
    ".bm-up{animation-name:bmUp}"
    ".bm-dn{animation-name:bmDn}"
    ".bm-v{animation-name:bmV}"
    ".bm-i{animation-name:bmI}"
    ".bm-s{animation-name:bmS}"
    ".bm-s-p0{animation-name:bmSP0}"
    ".bm-s-p1{animation-name:bmSP1}"
    ".bm-arc{animation-name:bmArc}"
    ".bm-zap{animation-name:bmZap}"
    ".rg-v{animation-name:rgV}"
    ".rg-i{animation-name:rgI}"
    ".rg-i-p0{animation-name:rgIP0}"
    ".rg-i-p1{animation-name:rgIP1}"
    ".rg-s{animation-name:rgS}"
    ".rg-b1{animation-name:rgB1;animation-timing-function:linear}"
    ".rg-b2{animation-name:rgB2;animation-timing-function:linear}"
    ".rg-b3{animation-name:rgB3;animation-timing-function:linear}"
    ".rg-b4{animation-name:rgB4;animation-timing-function:linear}"
    ".rg-b5{animation-name:rgB5;animation-timing-function:linear}"
    ".rg-b6{animation-name:rgB6;animation-timing-function:linear}"
    ".rg-ex1{animation-name:rgEx1}"
    ".rg-ex2{animation-name:rgEx2}"
    ".rg-ex3{animation-name:rgEx3}"
    ".rg-fel{animation-name:rgFel}"
    ".hp-s{animation-name:hpS}"
    ".hp-s-p0{animation-name:hpSP0}"
    ".hp-s-p1{animation-name:hpSP1}"
    ".hp-v{animation-name:hpV}"
    ".hp-v-p0{animation-name:hpVP0}"
    ".hp-v-p1{animation-name:hpVP1}"
    ".hp-i{animation-name:hpI}"
    ".hp-i-p0{animation-name:hpIP0}"
    ".hp-i-p1{animation-name:hpIP1}"
    ".hp-comet{animation-name:hpComet}"
    ".hp-dome{animation-name:hpDome}"
    ".hp-cl{animation-name:hpCl}"
    ".bt-v{animation-name:btV}"
    ".bt-i{animation-name:btI}"
    ".bt-s{animation-name:btS}"
    ".bt-bv{animation-name:btBv}"
    ".bt-bi{animation-name:btBi}"
    ".bt-orb1{animation-name:btOrb1}"
    ".bt-orb2{animation-name:btOrb2}"
    ".bt-vp0{animation-name:btVP0}"
    ".bt-vp1{animation-name:btVP1}"
    ".bt-ip0{animation-name:btIP0}"
    ".bt-ip1{animation-name:btIP1}"
    ".bt-cl{animation-name:btCl}"
    ".bk-v{animation-name:bkV}"
    ".bk-i{animation-name:bkI}"
    ".bk-vp0{animation-name:bkVP0}"
    ".bk-vp1{animation-name:bkVP1}"
    ".bk-ip0{animation-name:bkIP0}"
    ".bk-ip1{animation-name:bkIP1}"
    ".bk-wall{animation-name:bkWall}"
    ".bk-hit1{animation-name:bkHit1}"
    ".bk-hit2{animation-name:bkHit2}"
    ".bk-star{animation-name:bkStar}"
    ".bk-s{animation-name:bkS}"
    ".ns-v{animation-name:nsV}"
    ".ns-i{animation-name:nsI}"
    ".ns-s{animation-name:nsS}"
    ".ns-vg{animation-name:nsVg}"
    ".ns-ig{animation-name:nsIg}"
    ".ns-sl1{animation-name:nsSl1}"
    ".ns-sl2{animation-name:nsSl2}"
    ".ns-cl{animation-name:nsCl}"
    ".cf-s{animation-name:cfS}"
    ".cf-i{animation-name:cfI}"
    ".cf-v{animation-name:cfV}"
    ".cf-fl1{animation-name:cfFl1}"
    ".cf-fl2{animation-name:cfFl2}"
    ".cf-fl3{animation-name:cfFl3}"
    ".cf-fw1{animation-name:cfFw1}"
    ".cf-fw2{animation-name:cfFw2}"
    ".cf-fw3{animation-name:cfFw3}"
    "@keyframes bgTw{0%,100%{opacity:.16}50%{opacity:.62}}"
    "@keyframes feBg{0%{opacity:0;transform:translateY(-20px) rotate(-14deg)}22%{opacity:.55}100%{opacity:0;transform:translateY(58px) rotate(16deg)}}"
    "@keyframes qFloat{0%,100%{opacity:.86;transform:translateY(0)}50%{opacity:1;transform:translateY(-3px)}}"
    "@keyframes brVMv{0%,10%{transform:translate(0,0) scale(1)}14%{opacity:0;transform:translate(0,0) scale(.5)}18%{opacity:0;transform:translate(116px,-390px) scale(.5)}22%{opacity:1;transform:translate(116px,-390px) scale(1.06)}36%{transform:translate(66px,-248px) rotate(10deg)}46%{transform:translate(62px,-236px) rotate(-6deg)}66%{transform:translate(-6px,-120px) rotate(-14deg)}82%{transform:translate(10px,-18px) rotate(4deg)}100%{transform:translate(0,0) scale(1)}}"
    "@keyframes brIMv{0%,12%{transform:translate(0,0) scaleX(-1)}34%{transform:translate(-66px,-28px) scaleX(-1) rotate(12deg)}46%{transform:translate(-60px,-16px) scaleX(-1) rotate(-8deg)}66%{transform:translate(-132px,38px) scaleX(-1) rotate(-14deg)}84%{transform:translate(-26px,-10px) scaleX(-1) rotate(4deg)}100%{transform:translate(0,0) scaleX(-1)}}"
    "@keyframes brSMv{0%,12%{transform:translate(0,0) rotate(-4deg)}36%{transform:translate(66px,254px) rotate(14deg)}46%{transform:translate(56px,240px) rotate(-6deg)}66%{transform:translate(116px,120px) rotate(6deg)}84%{transform:translate(22px,20px) rotate(-4deg)}100%{transform:translate(0,0) rotate(-4deg)}}"
    "@keyframes brVP0{0%,18%{opacity:1}20%,76%{opacity:0}80%,100%{opacity:1}}"
    "@keyframes brVP1{0%,18%{opacity:0}20%,52%{opacity:1}54%,100%{opacity:0}}"
    "@keyframes brVP2{0%,52%{opacity:0}54%,76%{opacity:1}80%,100%{opacity:0}}"
    "@keyframes brIP0{0%,16%{opacity:1}18%,78%{opacity:0}82%,100%{opacity:1}}"
    "@keyframes brIP1{0%,16%{opacity:0}18%,78%{opacity:1}82%,100%{opacity:0}}"
    "@keyframes brSP0{0%,16%{opacity:1}18%,62%{opacity:0}66%,100%{opacity:1}}"
    "@keyframes brSP1{0%,16%{opacity:0}18%,62%{opacity:1}66%,100%{opacity:0}}"
    "@keyframes brZf1{0%,10%,24%,100%{opacity:0;transform:scale(.4)}14%,18%{opacity:1;transform:scale(1.3)}}"
    "@keyframes brZf2{0%,16%,28%,100%{opacity:0;transform:scale(.4)}20%,24%{opacity:1;transform:scale(1.35)}}"
    "@keyframes brCl1{0%,32%{opacity:0;transform:scale(.2) rotate(-18deg)}42%{opacity:1;transform:scale(1.35) rotate(10deg)}54%{opacity:.85;transform:scale(1.85) rotate(28deg)}66%,100%{opacity:0;transform:scale(2.2) rotate(42deg)}}"
    "@keyframes brRing{0%,34%{opacity:0;transform:scale(.3)}46%{opacity:.85;transform:scale(1.9)}62%,100%{opacity:0;transform:scale(2.8)}}"
    "@keyframes bmCore{0%,100%{transform:translate(0,0) scale(1)}22%{transform:translate(0,-58px) scale(1.22)}48%{transform:translate(0,48px) scale(1.14)}72%{transform:translate(0,-24px) scale(1.28)}86%{transform:translate(0,14px) scale(1.06)}}"
    "@keyframes bmUp{0%,100%{transform:scaleY(1)}22%{transform:scaleY(1.26)}48%{transform:scaleY(.78)}72%{transform:scaleY(1.12)}86%{transform:scaleY(.94)}}"
    "@keyframes bmDn{0%,100%{transform:scaleY(1)}22%{transform:scaleY(.74)}48%{transform:scaleY(1.24)}72%{transform:scaleY(.88)}86%{transform:scaleY(1.06)}}"
    "@keyframes bmV{0%,100%{transform:translate(0,0) scale(1)}22%{transform:translate(0,-6px) scale(1.06)}48%{transform:translate(0,5px) scale(.98)}72%{transform:translate(0,-4px) scale(1.04)}}"
    "@keyframes bmI{0%,100%{transform:translate(0,0) scale(1)}22%{transform:translate(0,-5px) scale(.98)}48%{transform:translate(0,6px) scale(1.06)}72%{transform:translate(0,-2px) scale(1.02)}}"
    "@keyframes bmS{0%,100%{transform:translate(0,0) rotate(-6deg)}28%{transform:translate(148px,118px) rotate(12deg)}54%{transform:translate(12px,226px) rotate(-10deg)}78%{transform:translate(154px,48px) rotate(10deg)}}"
    "@keyframes bmSP0{0%,18%{opacity:1}20%,70%{opacity:0}74%,100%{opacity:1}}"
    "@keyframes bmSP1{0%,18%{opacity:0}20%,70%{opacity:1}74%,100%{opacity:0}}"
    "@keyframes bmArc{0%,18%,42%,64%,100%{opacity:0;transform:scale(.5)}26%,34%{opacity:.95;transform:translate(18px,12px) scale(1.15)}52%,58%{opacity:.95;transform:translate(-18px,8px) scale(1.2)}}"
    "@keyframes bmZap{0%,20%,36%,54%,72%,100%{opacity:.22}24%,30%,58%,66%{opacity:1}}"
    "@keyframes rgV{0%,100%{transform:translate(0,0)}24%{transform:translate(10px,-120px) rotate(6deg)}50%{transform:translate(2px,-42px) rotate(-4deg)}76%{transform:translate(12px,-164px) rotate(6deg)}}"
    "@keyframes rgI{0%,100%{transform:translate(0,0) scaleX(-1)}20%{transform:translate(-26px,90px) scaleX(-1) rotate(12deg)}42%{transform:translate(6px,-84px) scaleX(-1) rotate(-10deg)}66%{transform:translate(-40px,138px) scaleX(-1) rotate(14deg)}86%{transform:translate(4px,-16px) scaleX(-1) rotate(-4deg)}}"
    "@keyframes rgIP0{0%,32%{opacity:1}34%,68%{opacity:0}70%,100%{opacity:1}}"
    "@keyframes rgIP1{0%,32%{opacity:0}34%,68%{opacity:1}70%,100%{opacity:0}}"
    "@keyframes rgS{0%,100%{transform:translate(0,0)}50%{transform:translate(20px,-22px) rotate(4deg)}}"
    "@keyframes rgB1{0%,4%{opacity:0;transform:translate(0,0) scale(.5)}10%{opacity:1;transform:translate(38px,-42px) scale(1)}26%{opacity:1;transform:translate(154px,-168px) scale(1.15)}30%,100%{opacity:0;transform:translate(172px,-188px) scale(1.4)}}"
    "@keyframes rgB2{0%,18%{opacity:0;transform:translate(0,0) scale(.5)}24%{opacity:1;transform:translate(44px,-18px) scale(1)}40%{opacity:1;transform:translate(158px,-66px) scale(1.15)}44%,100%{opacity:0;transform:translate(174px,-74px) scale(1.4)}}"
    "@keyframes rgB3{0%,32%{opacity:0;transform:translate(0,0) scale(.5)}38%{opacity:1;transform:translate(36px,-68px) scale(1)}54%{opacity:1;transform:translate(148px,-246px) scale(1.15)}58%,100%{opacity:0;transform:translate(166px,-268px) scale(1.4)}}"
    "@keyframes rgB4{0%,46%{opacity:0;transform:translate(0,0) scale(.5)}52%{opacity:1;transform:translate(48px,-8px) scale(1)}68%{opacity:1;transform:translate(160px,-28px) scale(1.12)}72%,100%{opacity:0;transform:translate(176px,-34px) scale(1.4)}}"
    "@keyframes rgB5{0%,60%{opacity:0;transform:translate(0,0) scale(.5)}66%{opacity:1;transform:translate(40px,-52px) scale(1)}82%{opacity:1;transform:translate(152px,-198px) scale(1.15)}86%,100%{opacity:0;transform:translate(168px,-218px) scale(1.4)}}"
    "@keyframes rgB6{0%,72%{opacity:0;transform:translate(0,0) scale(.5)}78%{opacity:1;transform:translate(42px,-34px) scale(1)}92%{opacity:1;transform:translate(154px,-122px) scale(1.15)}96%,100%{opacity:0;transform:translate(170px,-134px) scale(1.4)}}"
    "@keyframes rgEx1{0%,22%{opacity:0;transform:scale(.3)}28%{opacity:1;transform:scale(1.3)}36%,100%{opacity:0;transform:scale(1.8)}}"
    "@keyframes rgEx2{0%,48%{opacity:0;transform:scale(.3)}54%{opacity:1;transform:scale(1.35)}62%,100%{opacity:0;transform:scale(1.85)}}"
    "@keyframes rgEx3{0%,74%{opacity:0;transform:scale(.3)}80%{opacity:1;transform:scale(1.35)}88%,100%{opacity:0;transform:scale(1.85)}}"
    "@keyframes rgFel{0%,20%{opacity:0;transform:translate(0,0) scaleX(-1)}30%{opacity:.95;transform:translate(-34px,26px) scaleX(-1)}60%{opacity:.95;transform:translate(-156px,120px) scaleX(-1)}68%,100%{opacity:0;transform:translate(-174px,136px) scaleX(-1)}}"
    "@keyframes hpS{0%,10%{transform:translate(0,0) rotate(0)}26%{transform:translate(0,-66px) rotate(-4deg)}48%{transform:translate(0,378px) rotate(8deg)}58%{transform:translate(-10px,332px) rotate(-6deg)}80%{transform:translate(8px,92px) rotate(-2deg)}100%{transform:translate(0,0)}}"
    "@keyframes hpSP0{0%,24%{opacity:1}26%,60%{opacity:0}64%,100%{opacity:1}}"
    "@keyframes hpSP1{0%,24%{opacity:0}26%,60%{opacity:1}64%,100%{opacity:0}}"
    "@keyframes hpV{0%,34%{transform:translate(0,0) scale(1)}46%{transform:translate(0,-8px) scale(1.08)}58%{transform:translate(0,6px) scale(.96)}78%,100%{transform:translate(0,0) scale(1)}}"
    "@keyframes hpVP0{0%,26%{opacity:1}28%,72%{opacity:0}76%,100%{opacity:1}}"
    "@keyframes hpVP1{0%,26%{opacity:0}28%,72%{opacity:1}76%,100%{opacity:0}}"
    "@keyframes hpI{0%,38%{transform:translate(0,0) scaleX(-1)}50%{transform:translate(46px,-152px) scaleX(-1) rotate(-24deg)}68%{transform:translate(22px,-48px) scaleX(-1) rotate(10deg)}86%,100%{transform:translate(0,0) scaleX(-1)}}"
    "@keyframes hpIP0{0%,42%{opacity:1}44%,76%{opacity:0}80%,100%{opacity:1}}"
    "@keyframes hpIP1{0%,42%{opacity:0}44%,76%{opacity:1}80%,100%{opacity:0}}"
    "@keyframes hpComet{0%,26%,54%,100%{opacity:0;transform:translate(0,-72px) scaleY(.4)}34%{opacity:.95;transform:translate(0,22px) scaleY(1.2)}48%{opacity:1;transform:translate(0,320px) scaleY(1.5)}}"
    "@keyframes hpDome{0%,36%{opacity:0;transform:scale(.22)}48%{opacity:.95;transform:scale(1.18)}64%{opacity:.65;transform:scale(1.55)}78%,100%{opacity:0;transform:scale(1.9)}}"
    "@keyframes hpCl{0%,42%{opacity:0;transform:scale(.25)}48%{opacity:1;transform:scale(1.65)}62%,100%{opacity:0;transform:scale(2.35)}}"
    "@keyframes btV{0%{transform:translate(0,0) rotate(-4deg)}14%{transform:translate(-10px,-18px) rotate(6deg)}28%{transform:translate(8px,-26px) rotate(-6deg)}44%{transform:translate(-6px,-8px) rotate(5deg)}56%{transform:translate(36px,-112px) rotate(14deg)}68%{transform:translate(22px,-92px) rotate(-8deg)}84%,100%{transform:translate(0,0) rotate(-4deg)}}"
    "@keyframes btI{0%{transform:translate(0,0) scaleX(-1) rotate(4deg)}14%{transform:translate(10px,-22px) scaleX(-1) rotate(-7deg)}28%{transform:translate(-8px,-30px) scaleX(-1) rotate(6deg)}44%{transform:translate(6px,-10px) scaleX(-1) rotate(-5deg)}56%{transform:translate(-44px,82px) scaleX(-1) rotate(14deg)}68%{transform:translate(-30px,64px) scaleX(-1) rotate(-8deg)}84%,100%{transform:translate(0,0) scaleX(-1) rotate(4deg)}}"
    "@keyframes btS{0%,100%{transform:translate(0,0) rotate(-2deg)}50%{transform:translate(16px,-18px) rotate(3deg)}}"
    "@keyframes btBv{0%,46%{opacity:1;transform:scale(1)}50%,80%{opacity:0;transform:scale(1.45)}86%{opacity:.95;transform:scale(1.12)}92%,100%{opacity:1;transform:scale(1)}}"
    "@keyframes btBi{0%,46%{opacity:1;transform:scale(1)}50%,80%{opacity:0;transform:scale(1.45)}86%{opacity:.95;transform:scale(1.12)}92%,100%{opacity:1;transform:scale(1)}}"
    "@keyframes btOrb1{0%,68%{opacity:0;transform:translate(0,0) scale(.5)}74%{opacity:1;transform:translate(-96px,12px) scale(1.1)}84%{opacity:1;transform:translate(-186px,26px) scale(1.25)}88%,100%{opacity:0;transform:translate(-186px,26px) scale(1.6)}}"
    "@keyframes btOrb2{0%,70%{opacity:0;transform:translate(0,0) scale(.5)}76%{opacity:1;transform:translate(-42px,-38px) scale(1.1)}86%{opacity:1;transform:translate(-84px,-88px) scale(1.25)}90%,100%{opacity:0;transform:translate(-84px,-88px) scale(1.6)}}"
    "@keyframes btVP0{0%,46%{opacity:1}50%,82%{opacity:0}86%,100%{opacity:1}}"
    "@keyframes btVP1{0%,46%{opacity:0}50%,82%{opacity:1}86%,100%{opacity:0}}"
    "@keyframes btIP0{0%,46%{opacity:1}50%,82%{opacity:0}86%,100%{opacity:1}}"
    "@keyframes btIP1{0%,46%{opacity:0}50%,82%{opacity:1}86%,100%{opacity:0}}"
    "@keyframes btCl{0%,50%{opacity:0;transform:scale(.25)}58%{opacity:1;transform:scale(1.3)}68%,100%{opacity:0;transform:scale(1.85)}}"
    "@keyframes bkV{0%,10%{transform:translate(0,0) rotate(0)}32%{transform:translate(66px,-188px) rotate(10deg)}38%{transform:translate(58px,-170px) rotate(-18deg)}58%{transform:translate(-14px,16px) rotate(-10deg)}80%,100%{transform:translate(0,0) rotate(0)}}"
    "@keyframes bkI{0%,10%{transform:translate(0,0) scaleX(-1)}34%{transform:translate(-64px,168px) scaleX(-1) rotate(12deg)}40%{transform:translate(-56px,152px) scaleX(-1) rotate(-18deg)}60%{transform:translate(16px,-22px) scaleX(-1) rotate(-10deg)}82%,100%{transform:translate(0,0) scaleX(-1)}}"
    "@keyframes bkVP0{0%,34%{opacity:1}36%,76%{opacity:0}80%,100%{opacity:1}}"
    "@keyframes bkVP1{0%,34%{opacity:0}36%,76%{opacity:1}80%,100%{opacity:0}}"
    "@keyframes bkIP0{0%,36%{opacity:1}38%,78%{opacity:0}82%,100%{opacity:1}}"
    "@keyframes bkIP1{0%,36%{opacity:0}38%,78%{opacity:1}82%,100%{opacity:0}}"
    "@keyframes bkWall{0%,28%,100%{opacity:.68;transform:scaleX(.95)}36%{opacity:1;transform:scaleX(1.1) scaleY(1.06)}46%{opacity:.9;transform:scaleX(.98) scaleY(.96)}60%{opacity:.76;transform:scaleX(1)}}"
    "@keyframes bkHit1{0%,28%{opacity:0;transform:scale(.25)}34%{opacity:1;transform:scale(1.2)}44%,100%{opacity:0;transform:scale(1.8)}}"
    "@keyframes bkHit2{0%,30%{opacity:0;transform:scale(.25)}36%{opacity:1;transform:scale(1.2)}46%,100%{opacity:0;transform:scale(1.8)}}"
    "@keyframes bkStar{0%,32%{opacity:0;transform:translate(0,0) rotate(0)}38%{opacity:1;transform:translate(-18px,-24px) rotate(120deg)}62%{opacity:0;transform:translate(-34px,-44px) rotate(280deg)}100%{opacity:0}}"
    "@keyframes bkS{0%,100%{transform:translate(0,0)}50%{transform:translate(10px,-16px) rotate(2deg)}}"
    "@keyframes nsV{0%,100%{transform:translate(0,0)}22%{transform:translate(148px,-244px) rotate(10deg)}46%{transform:translate(12px,-340px) rotate(-6deg)}72%{transform:translate(126px,-122px) rotate(12deg)}}"
    "@keyframes nsI{0%,100%{transform:translate(0,0) scaleX(-1)}22%{transform:translate(-142px,146px) scaleX(-1) rotate(12deg)}46%{transform:translate(-16px,-12px) scaleX(-1) rotate(-8deg)}72%{transform:translate(-134px,238px) scaleX(-1) rotate(14deg)}}"
    "@keyframes nsS{0%,100%{transform:translate(0,0)}32%{transform:translate(124px,162px) rotate(10deg)}66%{transform:translate(14px,278px) rotate(-6deg)}}"
    "@keyframes nsVg{0%,100%{opacity:0;transform:translate(0,0)}20%,30%{opacity:.34;transform:translate(108px,-176px)}46%,56%{opacity:.32;transform:translate(12px,-260px)}72%,82%{opacity:.3;transform:translate(94px,-88px)}}"
    "@keyframes nsIg{0%,100%{opacity:0;transform:translate(0,0) scaleX(-1)}20%,30%{opacity:.34;transform:translate(-104px,106px) scaleX(-1)}46%,56%{opacity:.32;transform:translate(-10px,0) scaleX(-1)}72%,82%{opacity:.3;transform:translate(-98px,178px) scaleX(-1)}}"
    "@keyframes nsSl1{0%,18%,34%,68%,100%{opacity:0;transform:scale(.4) rotate(-22deg)}24%{opacity:1;transform:scale(1.25) rotate(8deg)}74%{opacity:1;transform:scale(1.3) rotate(-12deg)}}"
    "@keyframes nsSl2{0%,42%,58%,100%{opacity:0;transform:scale(.4) rotate(24deg)}48%{opacity:1;transform:scale(1.25) rotate(-8deg)}}"
    "@keyframes nsCl{0%,19%,35%,45%,60%,69%,84%,100%{opacity:0;transform:scale(.25)}24%,50%,74%{opacity:1;transform:scale(1.25)}}"
    "@keyframes cfS{0%,100%{transform:translate(0,0)}50%{transform:translate(14px,-22px) rotate(2deg)}}"
    "@keyframes cfI{0%,100%{transform:translate(0,0) scaleX(-1)}50%{transform:translate(-12px,-18px) scaleX(-1) rotate(-2deg)}}"
    "@keyframes cfV{0%,100%{transform:translate(0,0)}50%{transform:translate(8px,-14px)}}"
    "@keyframes cfFl1{0%,12%{opacity:0;transform:translate(0,0) scale(.5)}22%{opacity:1;transform:translate(0,-120px) scale(1)}40%{opacity:1;transform:translate(0,-340px) scale(1.1)}46%,100%{opacity:0;transform:translate(0,-360px) scale(1.3)}}"
    "@keyframes cfFl2{0%,34%{opacity:0;transform:translate(0,0) scale(.5)}44%{opacity:1;transform:translate(0,-100px) scale(1)}62%{opacity:1;transform:translate(0,-275px) scale(1.1)}68%,100%{opacity:0;transform:translate(0,-290px) scale(1.3)}}"
    "@keyframes cfFl3{0%,56%{opacity:0;transform:translate(0,0) scale(.5)}66%{opacity:1;transform:translate(0,-90px) scale(1)}84%{opacity:1;transform:translate(0,-230px) scale(1.1)}90%,100%{opacity:0;transform:translate(0,-245px) scale(1.3)}}"
    "@keyframes cfFw1{0%,40%{opacity:0;transform:scale(.2)}48%{opacity:1;transform:scale(1.3)}64%,100%{opacity:0;transform:scale(2.1)}}"
    "@keyframes cfFw2{0%,62%{opacity:0;transform:scale(.2)}70%{opacity:1;transform:scale(1.35)}86%,100%{opacity:0;transform:scale(2.2)}}"
    "@keyframes cfFw3{0%,84%{opacity:0;transform:scale(.2)}92%{opacity:1;transform:scale(1.3)}100%{opacity:0;transform:scale(2)}}"
    "@media(prefers-reduced-motion:reduce){"
    ".cy,.tw-bg,.tw-bg2,.fe-bg,.q-l{animation:none}"
    ".br-v-p1,.br-v-p2,.br-i-p1,.br-s-p1,.bm-s-p1,.rg-i-p1,.hp-s-p1,.hp-v-p1,.hp-i-p1,.bt-vp1,.bt-ip1,.bk-vp1,.bk-ip1,"
    ".br-zf1,.br-zf2,.br-cl1,.br-ring,.bm-arc,.rg-b1,.rg-b2,.rg-b3,.rg-b4,.rg-b5,.rg-b6,.rg-ex1,.rg-ex2,.rg-ex3,.rg-fel,"
    ".hp-comet,.hp-dome,.hp-cl,.bt-orb1,.bt-orb2,.bt-cl,.bk-hit1,.bk-hit2,.bk-star,.ns-vg,.ns-ig,.ns-sl1,.ns-sl2,.ns-cl,"
    ".cf-fl1,.cf-fl2,.cf-fl3,.cf-fw1,.cf-fw2,.cf-fw3{opacity:0}}"
)

TWINS_DEFS = (
    "<defs>"
    '<radialGradient id="auraTwinL" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0.18"/>'
    '<stop offset="56%" stop-color="#6366f1" stop-opacity="0.08"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="auraTwinR" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#a78bfa" stop-opacity="0.18"/>'
    '<stop offset="56%" stop-color="#38bdf8" stop-opacity="0.08"/>'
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

        os.makedirs(self.data_dir, exist_ok=True)
        self.state = self._load_state()
        self.render_live_svgs(static_default=static_default)

    def _default_state(self):
        return {
            "chatScene": "a01",
            "homeScene": "a05",
            "filter": "all",
            "fight": "lively",
            "twinsLayout": "split",
            "clarity": "balanced",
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
        if st.get("fight") not in CYCLE_SECONDS:
            st["fight"] = "lively"
        if st.get("twinsLayout") not in ("split", "right", "left"):
            st["twinsLayout"] = "split"
        if st.get("clarity") not in CLARITY_PRESETS:
            st["clarity"] = "balanced"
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

    def _atomic_write_theme_json(self, home_src, chat_src, chatcol_src):
        theme_obj = {
            "id": "pantheon-assistant",
            "label": "The Pantheon — Coding Assistant (Gemi & Anti)",
            "mode": "dark",
            "seeds": {
                "homeGlow": "#38bdf826",
            },
            "wallpapers": {
                "home": {"src": home_src, "rendering": "auto", "opacity": 1},
                "chat": {"src": chat_src, "rendering": "auto", "opacity": 1},
                "chatColumn": {"src": chatcol_src, "rendering": "auto", "opacity": 1},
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
        for prefix in ("chat-", "chatcol-", "home-"):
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

    def _multi_pose_boy(self, poses, mw, mh, ax, ay, motion_cls, extra_svg=""):
        imgs = []
        for idx, (skey, pcls, op) in enumerate(poses):
            dw, dh = fit_dim(self.sprites_meta[skey], mw, mh)
            href = f"data:image/webp;base64,{self.sprites_b64[skey]}"
            if pcls:
                imgs.append(
                    f'<image class="cy {pcls}" opacity="{op}" x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" '
                    f'width="{dw}" height="{dh}" href="{href}"/>'
                )
            else:
                imgs.append(
                    f'<image opacity="{op}" x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" '
                    f'width="{dw}" height="{dh}" href="{href}"/>'
                )
        inner = "".join(imgs) + extra_svg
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
            f'<circle cx="0" cy="{cy}" r="{radius}" fill="url(#bubFill)" stroke="#e9d5ff" stroke-width="1.8" stroke-opacity="0.86"/>'
            f'<ellipse cx="{hx}" cy="{hy}" rx="{rx}" ry="{ry}" fill="#ffffff" fill-opacity="0.48" transform="rotate(-25)"/>'
            "</g>"
        )

    def _build_boys_arena(self, aid, fight_mode, bs):
        parts = [f'<ellipse cx="130" cy="410" rx="{round(118 * bs, 1)}" ry="{round(290 * bs, 1)}" fill="url(#auraArena)"/>']

        if fight_mode == "brawl_3way":
            parts.append(
                self._multi_pose_boy(
                    [("hero_sanguinius", "br-s-p0", 1), ("sanguinius_dive", "br-s-p1", 0)],
                    92 * bs, 108 * bs, 66, 178, "br-s-mv",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("hero_illidan", "br-i-p0", 1), ("illidan_slash", "br-i-p1", 0)],
                    98 * bs, 102 * bs, 200, 444, "br-i-mv",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("hero_vegeta", "br-v-p0", 1), ("vegeta_dash", "br-v-p1", 0), ("vegeta_recoil", "br-v-p2", 0)],
                    86 * bs, 102 * bs, 64, 668, "br-v-mv",
                )
            )
            parts.append('<g transform="translate(64,620)"><g class="cy br-zf1" opacity="0"><use href="#bZFlash"/></g></g>')
            parts.append('<g transform="translate(180,236)"><g class="cy br-zf2" opacity="0"><use href="#bZFlash"/></g></g>')
            parts.append('<g transform="translate(132,404)"><g class="cy br-ring" opacity="0"><circle r="44" fill="none" stroke="#c084fc" stroke-width="2.4"/></g></g>')
            parts.append('<g transform="translate(132,404)"><g class="cy br-cl1" opacity="0"><use href="#bClash"/></g></g>')

        elif fight_mode == "aerial_duel":
            parts.append(
                '<g transform="translate(130,618)"><g class="cy bm-up" style="transform-origin:0 0">'
                '<rect x="-15" y="-232" width="30" height="232" rx="14" fill="url(#beamUp)"/>'
                '<rect x="-6" y="-232" width="12" height="232" rx="6" fill="#ffffff" fill-opacity="0.72"/>'
                "</g></g>"
            )
            parts.append(
                '<g transform="translate(130,152)"><g class="cy bm-dn" style="transform-origin:0 0">'
                '<rect x="-15" y="0" width="30" height="238" rx="14" fill="url(#beamDown)"/>'
                '<rect x="-6" y="0" width="12" height="238" rx="6" fill="#ecfdf5" fill-opacity="0.76"/>'
                "</g></g>"
            )
            parts.append(
                self._multi_pose_boy(
                    [("illidan_eyebeam", None, 1)],
                    108 * bs, 108 * bs, 130, 178, "bm-i",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("vegeta_beam", None, 1)],
                    100 * bs, 110 * bs, 130, 694, "bm-v",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("sanguinius_guard", "bm-s-p0", 1), ("sanguinius_dive", "bm-s-p1", 0)],
                    88 * bs, 102 * bs, 54, 316, "bm-s",
                )
            )
            parts.append('<g transform="translate(130,388)"><g class="cy bm-core"><use href="#bClash" transform="scale(1.18)"/></g></g>')
            parts.append('<g transform="translate(130,388)"><g class="cy bm-zap"><path d="M-28-64L-10-22L-24 14L-8 56M26-58L12-18L26 22L10 60" fill="none" stroke="#fef08a" stroke-width="1.6" stroke-linecap="round"/></g></g>')
            parts.append('<g transform="translate(128,412)"><g class="cy bm-arc" opacity="0"><use href="#bSlashGold"/></g></g>')

        elif fight_mode == "veg_vs_ill":
            parts.append(
                self._multi_pose_boy(
                    [("sanguinius_guard", None, 1)],
                    84 * bs, 98 * bs, 54, 152, "rg-s",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("vegeta_beam", None, 1)],
                    94 * bs, 106 * bs, 60, 668, "rg-v",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("illidan_slash", "rg-i-p0", 1), ("illidan_recoil", "rg-i-p1", 0)],
                    100 * bs, 104 * bs, 202, 396, "rg-i",
                )
            )
            parts.append('<g transform="translate(82,616)"><g class="cy rg-b1" opacity="0"><use href="#bHakai"/></g></g>')
            parts.append('<g transform="translate(82,530)"><g class="cy rg-b2" opacity="0"><use href="#bHakai"/></g></g>')
            parts.append('<g transform="translate(82,590)"><g class="cy rg-b3" opacity="0"><use href="#bHakai"/></g></g>')
            parts.append('<g transform="translate(82,472)"><g class="cy rg-b4" opacity="0"><use href="#bHakai"/></g></g>')
            parts.append('<g transform="translate(82,560)"><g class="cy rg-b5" opacity="0"><use href="#bHakai"/></g></g>')
            parts.append('<g transform="translate(82,502)"><g class="cy rg-b6" opacity="0"><use href="#bHakai"/></g></g>')
            parts.append('<g transform="translate(192,438)"><g class="cy rg-ex1" opacity="0"><use href="#bMiniBoom"/></g></g>')
            parts.append('<g transform="translate(182,318)"><g class="cy rg-ex2" opacity="0"><use href="#bMiniBoom"/></g></g>')
            parts.append('<g transform="translate(196,464)"><g class="cy rg-ex3" opacity="0"><use href="#bMiniBoom"/></g></g>')
            parts.append('<g transform="translate(184,380)"><g class="cy rg-fel" opacity="0"><use href="#bFel"/></g></g>')

        elif fight_mode == "hakai_pillar":
            parts.append('<g transform="translate(130,620)"><g class="cy hp-dome" opacity="0"><ellipse cx="0" cy="-42" rx="106" ry="120" fill="url(#domePurp)"/><circle cx="0" cy="-42" r="78" fill="none" stroke="#e9d5ff" stroke-width="2.2"/></g></g>')
            parts.append('<g transform="translate(130,196)"><g class="cy hp-comet" opacity="0"><rect x="-12" y="-120" width="24" height="120" rx="12" fill="url(#cometGold)"/></g></g>')
            parts.append(
                self._multi_pose_boy(
                    [("sanguinius_guard", "hp-s-p0", 1), ("sanguinius_dive", "hp-s-p1", 0)],
                    98 * bs, 114 * bs, 130, 178, "hp-s",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("hero_illidan", "hp-i-p0", 1), ("illidan_recoil", "hp-i-p1", 0)],
                    92 * bs, 98 * bs, 198, 434, "hp-i",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("hero_vegeta", "hp-v-p0", 1), ("vegeta_beam", "hp-v-p1", 0)],
                    92 * bs, 108 * bs, 130, 686, "hp-v",
                )
            )
            parts.append('<g transform="translate(130,554)"><g class="cy hp-cl" opacity="0"><use href="#bClash" transform="scale(1.15)"/></g></g>')

        elif fight_mode == "bubble_timeout":
            parts.append(
                self._multi_pose_boy(
                    [("sanguinius_guard", None, 1)],
                    92 * bs, 106 * bs, 128, 174, "bt-s",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("vegeta_recoil", "bt-vp0", 1), ("vegeta_dash", "bt-vp1", 0)],
                    86 * bs, 98 * bs, 84, 594, "bt-v",
                    extra_svg=self._bubble_overlay(round(58 * bs, 1), round(-46 * bs, 1), "bt-bv"),
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("illidan_recoil", "bt-ip0", 1), ("illidan_slash", "bt-ip1", 0)],
                    94 * bs, 98 * bs, 178, 392, "bt-i",
                    extra_svg=self._bubble_overlay(round(62 * bs, 1), round(-48 * bs, 1), "bt-bi"),
                )
            )
            parts.append('<g transform="translate(268,530)"><g class="cy bt-orb1" opacity="0"><circle r="12" fill="url(#bubFill)" stroke="#fde68a" stroke-width="1.8"/></g></g>')
            parts.append('<g transform="translate(268,430)"><g class="cy bt-orb2" opacity="0"><circle r="12" fill="url(#bubFill)" stroke="#7dd3fc" stroke-width="1.8"/></g></g>')
            parts.append('<g transform="translate(130,486)"><g class="cy bt-cl" opacity="0"><use href="#bClash" transform="scale(.92)"/></g></g>')

        elif fight_mode == "barrier_boink":
            parts.append(
                self._multi_pose_boy(
                    [("sanguinius_guard", None, 1)],
                    88 * bs, 102 * bs, 130, 148, "bk-s",
                )
            )
            parts.append('<g transform="translate(130,418)"><g class="cy bk-wall"><use href="#bHexWall"/></g></g>')
            parts.append(
                self._multi_pose_boy(
                    [("illidan_slash", "bk-ip0", 1), ("illidan_recoil", "bk-ip1", 0)],
                    96 * bs, 100 * bs, 198, 224, "bk-i",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("vegeta_dash", "bk-vp0", 1), ("vegeta_recoil", "bk-vp1", 0)],
                    88 * bs, 102 * bs, 64, 650, "bk-v",
                )
            )
            parts.append('<g transform="translate(128,448)"><g class="cy bk-hit1" opacity="0"><use href="#bMiniBoom" transform="scale(1.3)"/></g></g>')
            parts.append('<g transform="translate(134,388)"><g class="cy bk-hit2" opacity="0"><use href="#bMiniBoom" transform="scale(1.3)"/></g></g>')
            parts.append('<g transform="translate(96,422)"><g class="cy bk-star" opacity="0"><use href="#st" fill="#fde047" transform="scale(1.1)"/></g></g>')

        elif fight_mode == "night_spar":
            parts.append(self._ghost_boy("vegeta_dash", 82 * bs, 96 * bs, 58, 666, "ns-vg"))
            parts.append(self._ghost_boy("illidan_slash", 92 * bs, 96 * bs, 202, 276, "ns-ig"))
            parts.append(
                self._multi_pose_boy(
                    [("sanguinius_dive", None, 1)],
                    88 * bs, 104 * bs, 58, 174, "ns-s",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("illidan_slash", None, 1)],
                    96 * bs, 100 * bs, 202, 276, "ns-i",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("vegeta_dash", None, 1)],
                    86 * bs, 100 * bs, 58, 666, "ns-v",
                )
            )
            parts.append('<g transform="translate(132,390)"><g class="cy ns-sl1" opacity="0"><use href="#bSlashArc"/></g></g>')
            parts.append('<g transform="translate(132,456)"><g class="cy ns-sl2" opacity="0"><use href="#bSlashGold"/></g></g>')
            parts.append('<g transform="translate(132,412)"><g class="cy ns-cl" opacity="0"><use href="#bClash" transform="scale(1.05)"/></g></g>')

        else:
            parts.append(
                self._multi_pose_boy(
                    [("sanguinius_guard", None, 1)],
                    94 * bs, 110 * bs, 128, 300, "cf-s",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("illidan_eyebeam", None, 1)],
                    96 * bs, 98 * bs, 186, 514, "cf-i",
                )
            )
            parts.append(
                self._multi_pose_boy(
                    [("vegeta_beam", None, 1)],
                    90 * bs, 104 * bs, 74, 678, "cf-v",
                )
            )
            parts.append('<g transform="translate(78,568)"><g class="cy cf-fl1" opacity="0"><use href="#bHakai"/></g></g>')
            parts.append('<g transform="translate(182,424)"><g class="cy cf-fl2" opacity="0"><use href="#bFel"/></g></g>')
            parts.append('<g transform="translate(128,266)"><g class="cy cf-fl3" opacity="0"><use href="#bGold"/></g></g>')
            parts.append('<g transform="translate(78,196)"><g class="cy cf-fw1" opacity="0"><use href="#bClash" transform="scale(.88)"/></g></g>')
            parts.append('<g transform="translate(182,138)"><g class="cy cf-fw2" opacity="0"><use href="#bClash" transform="scale(.95)"/></g></g>')
            parts.append('<g transform="translate(128,88)"><g class="cy cf-fw3" opacity="0"><use href="#bClash" transform="scale(1.08)"/></g></g>')

        return "".join(parts)

    def build_chat_svg(self, aid, size="small", fight="lively", quotes=True, clarity="balanced"):
        meta = self.scenes_by_id[aid]
        cfg = SIZE_PRESETS.get(size, SIZE_PRESETS["small"])
        cl = CLARITY_PRESETS.get(clarity, CLARITY_PRESETS["balanced"])
        cycle = CYCLE_SECONDS.get(fight, "9.6s")
        boys_svg = self._build_boys_arena(aid, meta["fightMode"], cfg["boy_scale"])

        q_svg = ""
        qpair = ASSIST_QUOTES.get(aid)
        if quotes and qpair and qpair[0]:
            lq = qpair[0]
            q_svg = render_quote_pill(lq[0], lq[1], 128, 42, min_x=8.0, max_x=252.0, cls="q-l")

        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"{CHAT_DEFS}<style>{CHAT_CSS}</style>"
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
            f'<g id="boysArena" opacity="{cl["boys"]}" style="--cycle:{cycle}">'
            '<g transform="translate(28,96)"><g class="fe-bg"><use href="#fe"/></g></g>'
            f"{boys_svg}{q_svg}</g></svg></svg>"
        )

    def build_chatcol_svg(self, aid, size="small", layout="split", quotes=True, clarity="balanced"):
        meta = self.scenes_by_id[aid]
        cfg = SIZE_PRESETS.get(size, SIZE_PRESETS["small"])
        cl = CLARITY_PRESETS.get(clarity, CLARITY_PRESETS["balanced"])
        tw_cy = 696 if meta["waistUp"] else 712
        parts = []
        q_anchor_x = 768.0
        q_top_y = tw_cy - 92.0

        if layout == "split" and meta.get("splitCapable"):
            gemi_b64 = self._read_b64(f"{aid}_gemi.webp")
            anti_b64 = self._read_b64(f"{aid}_anti.webp")
            gw, gh = fit_dim(meta["gemiSize"], cfg["single_w"], cfg["single_h"])
            aw, ah = fit_dim(meta["antiSize"], cfg["single_w"], cfg["single_h"])
            lx, rx = 76.0, 788.0

            if meta.get("antiOnLeft"):
                left_item = ("auraTwinR", lx, aw, ah, anti_b64, "tw-calm")
                right_item = ("auraTwinL", rx, gw, gh, gemi_b64, "tw-calm-alt")
                q_anchor_x = rx
                q_top_y = tw_cy - gh
            else:
                left_item = ("auraTwinL", lx, gw, gh, gemi_b64, "tw-calm")
                right_item = ("auraTwinR", rx, aw, ah, anti_b64, "tw-calm-alt")
                q_anchor_x = lx
                q_top_y = tw_cy - gh

            for aura_id, ax, dw, dh, b64, cls in (left_item, right_item):
                parts.append(
                    f'<ellipse cx="{ax}" cy="{round(tw_cy - dh * 0.48, 1)}" rx="{round(dw * 0.62, 1)}" ry="{round(dh * 0.52, 1)}" fill="url(#{aura_id})"/>'
                    f'<g transform="translate({ax},{tw_cy})"><g class="{cls}">'
                    f'<image x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" width="{dw}" height="{dh}" href="data:image/webp;base64,{b64}"/>'
                    "</g></g>"
                )
        else:
            duo_b64 = self._read_b64(f"{aid}.webp")
            dw, dh = fit_dim(meta["twinsSize"], cfg["duo_w"], cfg["duo_h"])
            ax = round(dw * 0.5 + 22, 1) if layout == "left" else round(864.0 - dw * 0.5 - 22, 1)
            q_anchor_x = ax
            q_top_y = tw_cy - dh
            parts.append(
                f'<ellipse cx="{ax}" cy="{round(tw_cy - dh * 0.48, 1)}" rx="{round(dw * 0.6, 1)}" ry="{round(dh * 0.52, 1)}" fill="url(#auraTwinL)"/>'
                f'<g transform="translate({ax},{tw_cy})"><g class="tw-calm">'
                f'<image x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" width="{dw}" height="{dh}" href="data:image/webp;base64,{duo_b64}"/>'
                "</g></g>"
            )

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

    def build_home_svg(self, aid):
        meta = self.scenes_by_id[aid]
        tw_b64 = self._read_b64(f"{aid}.webp")
        tw_w, tw_h = fit_dim(meta["twinsSize"], 248.0, 214.0)
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
            f"{TWINS_DEFS}<style>{TWINS_CSS}</style>"
            '<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1100 620" preserveAspectRatio="xMidYMin meet">'
            '<ellipse cx="550" cy="172" rx="250" ry="136" fill="url(#auraTwinL)"/>'
            f'<g transform="translate(550,276)"><g class="tw-calm">'
            f'<image x="{round(-tw_w / 2, 1)}" y="{round(-tw_h, 1)}" width="{tw_w}" height="{tw_h}" href="data:image/webp;base64,{tw_b64}"/>'
            "</g></g></svg></svg>"
        )

    def render_live_svgs(self, static_default=False):
        with self.lock:
            chat_svg = self.build_chat_svg(
                self.state["chatScene"],
                self.state["size"],
                self.state["fight"],
                self.state["quotes"],
                self.state["clarity"],
            )
            chatcol_svg = self.build_chatcol_svg(
                self.state["chatScene"],
                self.state["size"],
                self.state["twinsLayout"],
                self.state["quotes"],
                self.state["clarity"],
            )
            home_svg = self.build_home_svg(self.state["homeScene"])
            if static_default:
                self._atomic_write_svg("live-chat.svg", chat_svg)
                self._atomic_write_svg("live-chatcol.svg", chatcol_svg)
                self._atomic_write_svg("live-home.svg", home_svg)
                self._atomic_write_theme_json(
                    "assets/assistant/live-home.svg",
                    "assets/assistant/live-chat.svg",
                    "assets/assistant/live-chatcol.svg",
                )
            else:
                rev = max(0, int(self.state.get("rev", 0))) + 1
                self.state["rev"] = rev
                self._save_state()
                os.makedirs(self.live_dir, exist_ok=True)
                chat_rel = f"live/chat-{rev}.svg"
                chatcol_rel = f"live/chatcol-{rev}.svg"
                home_rel = f"live/home-{rev}.svg"
                self._atomic_write_svg(chat_rel, chat_svg)
                self._atomic_write_svg(chatcol_rel, chatcol_svg)
                self._atomic_write_svg(home_rel, home_svg)
                self._atomic_write_theme_json(
                    f"assets/assistant/{home_rel}",
                    f"assets/assistant/{chat_rel}",
                    f"assets/assistant/{chatcol_rel}",
                )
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
                "twinsLayout": self.state["twinsLayout"],
                "clarity": self.state["clarity"],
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

    def set_config(
        self,
        filter_val=None,
        fight=None,
        twins_layout=None,
        clarity=None,
        size=None,
        quotes=None,
        interval_minutes=None,
    ):
        with self.lock:
            if filter_val in ("all", "brawl", "breakup"):
                self.state["filter"] = filter_val
                pool = self._pool()
                if self.state["chatScene"] not in pool:
                    self.state["chatScene"] = pool[0]
                if self.state["homeScene"] not in pool:
                    self.state["homeScene"] = pool[1 % len(pool)]
            if fight in CYCLE_SECONDS:
                self.state["fight"] = fight
            if twins_layout in ("split", "right", "left"):
                self.state["twinsLayout"] = twins_layout
            if clarity in CLARITY_PRESETS:
                self.state["clarity"] = clarity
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
                    "serverInfo": {"name": "pantheon-assistant", "version": "13.0.0"},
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
                    "description": "Open the Pantheon Assistant panel: clear, translucent Gemi & Anti framed on opposite sides of the chat input while Vegeta, Illidan & Sanguinius have multi-pose anime brawls in the far-left empty margin.",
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
                    "description": "Update pool filter, fight intensity, twin layout (split/right/left), clarity preset, size, quotes toggle, or auto-shuffle interval.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "filter": {"type": "string", "enum": ["all", "brawl", "breakup"]},
                            "fight": {"type": "string", "enum": ["chill", "lively", "chaos"]},
                            "twinsLayout": {"type": "string", "enum": ["split", "right", "left"]},
                            "clarity": {"type": "string", "enum": ["subtle", "balanced", "vivid"]},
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
                        f"Pantheon Assistant ready. Active: #{cur['num']} {cur['title']} "
                        f"(fight={self.state['fight']}, twins={self.state['twinsLayout']}, clarity={self.state['clarity']}, size={self.state['size']})."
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
                    twins_layout=targs.get("twinsLayout"),
                    clarity=targs.get("clarity"),
                    size=targs.get("size"),
                    quotes=targs.get("quotes"),
                    interval_minutes=targs.get("intervalMinutes"),
                )
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Updated Assistant config: filter={self.state['filter']}, fight={self.state['fight']}, "
                        f"twins={self.state['twinsLayout']}, clarity={self.state['clarity']}, size={self.state['size']}, "
                        f"quotes={self.state['quotes']}, timer={self.state['intervalMinutes']}m"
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
        sys.stderr.write("Rendered Assistant live-chat.svg, live-chatcol.svg, live-home.svg, and themes/pantheon-assistant.json\n")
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
