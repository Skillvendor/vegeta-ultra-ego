LIVE25D_DEFS = (
    '<radialGradient id="g25Gold" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#fbbf24" stop-opacity="0.22"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="g25Fel" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#34d399" stop-opacity="0.22"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="g25Purp" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#a855f7" stop-opacity="0.24"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="g25Cyan" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0.22"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="tailPurp" x1="1" y1="0" x2="0" y2="0">'
    '<stop offset="0%" stop-color="#f5d0fe" stop-opacity="0.95"/>'
    '<stop offset="45%" stop-color="#a855f7" stop-opacity="0.65"/>'
    '<stop offset="100%" stop-color="#a855f7" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="tailCyan" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0%" stop-color="#e0f2fe" stop-opacity="0.95"/>'
    '<stop offset="45%" stop-color="#38bdf8" stop-opacity="0.65"/>'
    '<stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/></linearGradient>'
    '<g id="spHakai">'
    '<rect x="-44" y="-3" width="44" height="6" rx="3" fill="url(#tailPurp)"/>'
    '<circle r="8.5" fill="#9333ea" fill-opacity="0.55"/>'
    '<circle r="4.5" fill="#f5d0fe"/>'
    '<path d="M-12-5L-5-2L-9 4M-4 6L2 2L6 7" fill="none" stroke="#e9d5ff" stroke-width="1.2" stroke-linecap="round"/>'
    "</g>"
    '<g id="spFel">'
    '<path d="M-10-13C6-9 12-2 12 0C12 2 6 9 -10 13C-2 6 0 2 0 0C0-2-2-6-10-13Z" fill="#34d399" fill-opacity="0.86"/>'
    '<path d="M-4-9C5-5 8-1 8 0C8 1 5 5 -4 9C0 4 2 1 2 0C2-1 0-4-4-9Z" fill="#d1fae5"/>'
    "</g>"
    '<g id="spGold">'
    '<path d="M-10-14C7-9 13-2 13 0C13 2 7 9 -10 14C-2 6 1 2 1 0C1-2-2-6-10-14Z" fill="#f59e0b" fill-opacity="0.86"/>'
    '<path d="M-4-9C5-5 9-1 9 0C9 1 5 5 -4 9C0 4 2 1 2 0C2-1 0-4-4-9Z" fill="#fef9c3"/>'
    "</g>"
    '<g id="spSapph">'
    '<rect x="0" y="-2.5" width="42" height="5" rx="2.5" fill="url(#tailCyan)"/>'
    '<path d="M10-13C-6-9-12-2-12 0C-12 2-6 9 10 13C2 6 0 2 0 0C0-2 2-6 10-13Z" fill="#38bdf8" fill-opacity="0.9"/>'
    '<path d="M4-9C-5-5-8-1-8 0C-8 1-5 5 4 9C0 4-2 1-2 0C-2-1 0-4 4-9Z" fill="#f0f9ff"/>'
    "</g>"
    '<g id="spShield">'
    '<ellipse rx="14" ry="26" fill="none" stroke="#a78bfa" stroke-width="2" stroke-opacity="0.85"/>'
    '<ellipse rx="10" ry="20" fill="none" stroke="#fde68a" stroke-width="1.2" stroke-opacity="0.7"/>'
    '<use href="#st" fill="#ffffff" transform="scale(.7)"/>'
    "</g>"
    '<g id="spClash">'
    '<circle r="24" fill="none" stroke="#fef08a" stroke-width="2.2" stroke-opacity="0.85"/>'
    '<circle r="15" fill="none" stroke="#38bdf8" stroke-width="1.6" stroke-opacity="0.8"/>'
    '<path d="M-24-20L24 20M24-20L-24 20" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>'
    '<path d="M-20-16L20 16M20-16L-20 16" stroke="#34d399" stroke-width="4.5" stroke-opacity="0.45" stroke-linecap="round"/>'
    '<use href="#st" fill="#ffffff" transform="scale(1.3)"/>'
    "</g>"
    '<g id="spBug">'
    '<ellipse cx="0" cy="0" rx="6.5" ry="5" fill="#ef4444"/>'
    '<circle cx="5" cy="-1" r="2.6" fill="#991b1b"/>'
    '<path d="M6-3L9-6M6-1L10-2M-4 3L-7 6M0 4L0 7M4 3L6 6" stroke="#fca5a5" stroke-width="1.2" stroke-linecap="round"/>'
    '<circle cx="-1.5" cy="-1.5" r="1.4" fill="#fee2e2"/>'
    "</g>"
)

LIVE25D_CSS = (
    ".d25-l{animation:d25L 4.4s ease-in-out infinite}"
    ".d25-r{animation:d25R 4.8s ease-in-out -1.5s infinite}"
    ".mv-sang{animation:mvSang 11s ease-in-out infinite}"
    ".mv-ill{animation:mvIll 9.5s ease-in-out -2.2s infinite}"
    ".mv-veg-pat{animation:mvVegPat 12s ease-in-out infinite}"
    ".mv-gimi-pat{animation:mvGimiPat 11.5s ease-in-out -3s infinite}"
    ".mv-anti-orb{animation:mvAntiOrb 10.5s ease-in-out -1.2s infinite}"
    ".mv-chase-v{animation:mvChaseV 13s linear infinite}"
    ".mv-chase-i{animation:mvChaseI 13s linear infinite}"
    ".mv-bug{animation:mvBug 13s linear infinite}"
    ".mv-peek{animation:mvPeek 8s ease-in-out infinite}"
    ".mv-lant{animation:mvLant 6.5s ease-in-out infinite}"
    ".mv-sit{animation:mvSit 3.6s ease-in-out infinite}"
    ".mv-dash-l{animation:mvDashL 6.4s ease-in-out infinite}"
    ".mv-dash-l2{animation:mvDashL2 6.4s ease-in-out infinite}"
    ".mv-dash-r{animation:mvDashR 6.4s ease-in-out infinite}"
    ".mv-clash{animation:mvClash 6.4s ease-out infinite}"
    ".mv-recoil-l{animation:mvRecL 4.2s ease-in-out infinite}"
    ".mv-recoil-r{animation:mvRecR 4.2s ease-in-out -2.1s infinite}"
    ".mv-fig8a{animation:mvFig8A 10s ease-in-out infinite}"
    ".mv-fig8b{animation:mvFig8B 10s ease-in-out infinite}"
    ".mv-roam1{animation:mvRoam1 22s ease-in-out infinite}"
    ".mv-roam2{animation:mvRoam2 19s ease-in-out -4s infinite}"
    ".mv-roam3{animation:mvRoam3 17s ease-in-out -2s infinite}"
    ".mv-roam4{animation:mvRoam4 20s ease-in-out -6s infinite}"
    ".mv-roam5{animation:mvRoam5 18s ease-in-out -3s infinite}"
    ".sp-hakai{animation:spHakai 4.6s cubic-bezier(.35,.05,.65,.95) infinite}"
    ".sp-fel{animation:spFel 5.2s ease-in-out -1.6s infinite}"
    ".sp-gold{animation:spGold 5.8s ease-in-out -2.8s infinite}"
    ".sp-sapph{animation:spSapph 4.6s cubic-bezier(.35,.05,.65,.95) -2.3s infinite}"
    ".sp-def-r{animation:spDefR 4.6s ease-out infinite}"
    ".sp-def-l{animation:spDefL 4.6s ease-out -2.3s infinite}"
    ".sp-fast{animation-duration:3.1s!important}"
    "@keyframes d25L{0%,100%{transform:translate(0,0) rotate(-.8deg) scale(1)}50%{transform:translate(4px,-5px) rotate(1.1deg) scale(1.022)}}"
    "@keyframes d25R{0%,100%{transform:translate(0,0) rotate(.8deg) scale(1)}50%{transform:translate(-4px,-5px) rotate(-1.1deg) scale(1.022)}}"
    "@keyframes mvSang{0%,100%{transform:translate(0,0) rotate(-1.5deg)}50%{transform:translate(24px,-38px) rotate(2deg)}}"
    "@keyframes mvIll{0%,100%{transform:translate(0,0) rotate(1deg)}35%{transform:translate(30px,-52px) rotate(-2deg)}70%{transform:translate(10px,-20px) rotate(1.5deg)}}"
    "@keyframes mvVegPat{0%{transform:translate(0,0) scaleX(1)}44%{transform:translate(168px,-4px) scaleX(1)}50%{transform:translate(168px,0) scaleX(-1)}94%{transform:translate(0,-4px) scaleX(-1)}100%{transform:translate(0,0) scaleX(1)}}"
    "@keyframes mvGimiPat{0%{transform:translate(0,0) scaleX(1)}46%{transform:translate(-152px,-6px) scaleX(1)}52%{transform:translate(-152px,-2px) scaleX(-1)}96%{transform:translate(0,-6px) scaleX(-1)}100%{transform:translate(0,0) scaleX(1)}}"
    "@keyframes mvAntiOrb{0%,100%{transform:translate(0,0) rotate(-3deg)}50%{transform:translate(-34px,28px) rotate(4deg)}}"
    "@keyframes mvChaseV{0%{transform:translate(0,0) scaleX(1)}12%{transform:translate(105px,-7px) scaleX(1)}24%{transform:translate(210px,0) scaleX(1)}36%{transform:translate(315px,-7px) scaleX(1)}46%{transform:translate(400px,0) scaleX(1)}50%{transform:translate(400px,0) scaleX(-1)}62%{transform:translate(295px,-7px) scaleX(-1)}74%{transform:translate(190px,0) scaleX(-1)}86%{transform:translate(85px,-7px) scaleX(-1)}96%{transform:translate(0,0) scaleX(-1)}100%{transform:translate(0,0) scaleX(1)}}"
    "@keyframes mvChaseI{0%{transform:translate(0,-4px) scaleX(1)}12%{transform:translate(105px,0) scaleX(1)}24%{transform:translate(210px,-7px) scaleX(1)}36%{transform:translate(315px,0) scaleX(1)}46%{transform:translate(400px,-4px) scaleX(1)}50%{transform:translate(400px,-4px) scaleX(-1)}62%{transform:translate(295px,0) scaleX(-1)}74%{transform:translate(190px,-7px) scaleX(-1)}86%{transform:translate(85px,0) scaleX(-1)}96%{transform:translate(0,-4px) scaleX(-1)}100%{transform:translate(0,-4px) scaleX(1)}}"
    "@keyframes mvBug{0%{transform:translate(0,0) scaleX(1)}12%{transform:translate(105px,-12px) scaleX(1)}24%{transform:translate(210px,0) scaleX(1)}36%{transform:translate(315px,-12px) scaleX(1)}46%{transform:translate(400px,0) scaleX(1)}50%{transform:translate(400px,0) scaleX(-1)}62%{transform:translate(295px,-12px) scaleX(-1)}74%{transform:translate(190px,0) scaleX(-1)}86%{transform:translate(85px,-12px) scaleX(-1)}96%{transform:translate(0,0) scaleX(-1)}100%{transform:translate(0,0) scaleX(1)}}"
    "@keyframes mvPeek{0%,18%,100%{transform:translate(34px,0) rotate(5deg);opacity:.45}35%,68%{transform:translate(-8px,-4px) rotate(-3deg);opacity:1}82%{transform:translate(34px,0) rotate(5deg);opacity:.45}}"
    "@keyframes mvLant{0%,100%{transform:translate(0,0) rotate(-2deg)}50%{transform:translate(14px,-26px) rotate(2deg)}}"
    "@keyframes mvSit{0%,100%{transform:translateY(0) rotate(-1deg)}50%{transform:translateY(-3.5px) rotate(1.2deg)}}"
    "@keyframes mvDashL{0%,28%,100%{transform:translate(0,0) rotate(0deg)}45%{transform:translate(268px,-12px) rotate(5deg)}55%{transform:translate(252px,-16px) rotate(-4deg)}72%{transform:translate(0,0) rotate(0deg)}}"
    "@keyframes mvDashL2{0%,28%,100%{transform:translate(0,0) rotate(0deg)}44%{transform:translate(236px,8px) rotate(4deg)}56%{transform:translate(220px,4px) rotate(-3deg)}72%{transform:translate(0,0) rotate(0deg)}}"
    "@keyframes mvDashR{0%,28%,100%{transform:translate(0,0) rotate(0deg)}45%{transform:translate(-268px,-12px) rotate(-5deg)}55%{transform:translate(-252px,-16px) rotate(4deg)}72%{transform:translate(0,0) rotate(0deg)}}"
    "@keyframes mvClash{0%,42%{opacity:0;transform:scale(.25) rotate(-20deg)}48%{opacity:1;transform:scale(1.18) rotate(8deg)}58%{opacity:.7;transform:scale(1.55) rotate(24deg)}66%,100%{opacity:0;transform:scale(1.85) rotate(35deg)}}"
    "@keyframes mvRecL{0%,100%{transform:translate(0,0)}22%{transform:translate(18px,-4px) rotate(2deg)}35%{transform:translate(-6px,0) rotate(-1.5deg)}}"
    "@keyframes mvRecR{0%,100%{transform:translate(0,0)}22%{transform:translate(-18px,-4px) rotate(-2deg)}35%{transform:translate(6px,0) rotate(1.5deg)}}"
    "@keyframes mvFig8A{0%,100%{transform:translate(0,0) scale(1)}25%{transform:translate(-34px,-26px) scale(.94)}50%{transform:translate(0,-48px) scale(1.03)}75%{transform:translate(26px,-22px) scale(1.05)}}"
    "@keyframes mvFig8B{0%,100%{transform:translate(0,-48px) scale(1.03)}25%{transform:translate(26px,-22px) scale(1.05)}50%{transform:translate(0,0) scale(.95)}75%{transform:translate(-34px,-26px) scale(.94)}}"
    "@keyframes mvRoam1{0%,100%{transform:translate(0,0)}50%{transform:translate(160px,-52px)}}"
    "@keyframes mvRoam2{0%,100%{transform:translate(0,0)}50%{transform:translate(110px,46px)}}"
    "@keyframes mvRoam3{0%,100%{transform:translate(0,0) scaleX(1)}46%{transform:translate(240px,-14px) scaleX(1)}50%{transform:translate(240px,-14px) scaleX(-1)}96%{transform:translate(0,0) scaleX(-1)}}"
    "@keyframes mvRoam4{0%,100%{transform:translate(0,0)}50%{transform:translate(-170px,-42px)}}"
    "@keyframes mvRoam5{0%,100%{transform:translate(0,0)}50%{transform:translate(-140px,56px)}}"
    "@keyframes spHakai{0%,14%{opacity:0;transform:translate(0,0) scale(.55)}22%{opacity:1;transform:translate(36px,-3px) scale(1)}72%{opacity:1;transform:translate(615px,-6px) scale(1.06)}80%,100%{opacity:0;transform:translate(645px,-6px) scale(1.35)}}"
    "@keyframes spFel{0%,12%{opacity:0;transform:translate(0,0) rotate(-18deg) scale(.6)}22%{opacity:.95;transform:translate(45px,-8px) rotate(12deg) scale(1)}74%{opacity:.95;transform:translate(590px,4px) rotate(26deg) scale(1.05)}84%,100%{opacity:0;transform:translate(630px,8px) rotate(40deg) scale(1.25)}}"
    "@keyframes spGold{0%,16%{opacity:0;transform:translate(0,0) scale(.6)}26%{opacity:.92;transform:translate(48px,-12px) scale(1)}74%{opacity:.92;transform:translate(580px,10px) scale(1.05)}84%,100%{opacity:0;transform:translate(620px,14px) scale(1.2)}}"
    "@keyframes spSapph{0%,14%{opacity:0;transform:translate(0,0) scale(.6)}22%{opacity:1;transform:translate(-38px,-4px) scale(1)}72%{opacity:1;transform:translate(-615px,-2px) scale(1.06)}80%,100%{opacity:0;transform:translate(-645px,0) scale(1.3)}}"
    "@keyframes spDefR{0%,70%{opacity:0;transform:scale(.4)}76%{opacity:1;transform:scale(1.08)}88%,100%{opacity:0;transform:scale(1.45)}}"
    "@keyframes spDefL{0%,70%{opacity:0;transform:scale(.4)}76%{opacity:1;transform:scale(1.08)}88%,100%{opacity:0;transform:scale(1.45)}}"
    "@media(prefers-reduced-motion:reduce){"
    ".d25-l,.d25-r,.mv-sang,.mv-ill,.mv-veg-pat,.mv-gimi-pat,.mv-anti-orb,"
    ".mv-chase-v,.mv-chase-i,.mv-bug,.mv-peek,.mv-lant,.mv-sit,"
    ".mv-dash-l,.mv-dash-l2,.mv-dash-r,.mv-clash,.mv-recoil-l,.mv-recoil-r,"
    ".mv-fig8a,.mv-fig8b,.mv-roam1,.mv-roam2,.mv-roam3,.mv-roam4,.mv-roam5,"
    ".sp-hakai,.sp-fel,.sp-gold,.sp-sapph,.sp-def-r,.sp-def-l{animation:none}"
    ".mv-clash,.sp-hakai,.sp-fel,.sp-gold,.sp-sapph,.sp-def-r,.sp-def-l{opacity:0}}"
)

SCALE_MULT = {
    "micro": 0.64,
    "tiny": 0.78,
    "small": 0.96,
    "medium": 1.22,
}


def fit_sprite(meta_wh, max_w, max_h):
    w, h = meta_wh
    sc = min(max_w / max(w, 1), max_h / max(h, 1))
    return round(w * sc, 1), round(h * sc, 1)


def sprite_node(b64, meta_wh, max_w, max_h, ax, ay, cls, aura_id=None, opacity=None):
    dw, dh = fit_sprite(meta_wh, max_w, max_h)
    op_attr = f' opacity="{opacity}"' if opacity is not None else ""
    aura_svg = ""
    if aura_id:
        arx = round(dw * 0.62, 1)
        ary = round(dh * 0.48, 1)
        aura_svg = f'<ellipse cx="0" cy="{round(-dh * 0.48, 1)}" rx="{arx}" ry="{ary}" fill="url(#{aura_id})"/>'
    return (
        f'<g transform="translate({ax},{ay})"{op_attr}>'
        f'<g class="{cls}">{aura_svg}'
        f'<image x="{round(-dw/2,1)}" y="{round(-dh,1)}" width="{dw}" height="{dh}" href="data:image/webp;base64,{b64}"/>'
        "</g></g>"
    )


def build_cross_spells_svg(motion, intense=False):
    if motion == "calm":
        return ""
    fast = " sp-fast" if motion == "clash" else ""
    layers = [
        f'<g transform="translate(116,646)"><g class="sp-hakai{fast}"><use href="#spHakai"/></g></g>',
        f'<g transform="translate(748,634)"><g class="sp-sapph{fast}"><use href="#spSapph"/></g></g>',
        f'<g transform="translate(754,644)"><g class="sp-def-r{fast}"><use href="#spShield"/></g></g>',
        f'<g transform="translate(110,636)"><g class="sp-def-l{fast}"><use href="#spShield"/></g></g>',
    ]
    if motion == "clash" or intense:
        layers.append(f'<g transform="translate(122,624)"><g class="sp-fel{fast}"><use href="#spFel"/></g></g>')
        layers.append(f'<g transform="translate(108,610)"><g class="sp-gold{fast}"><use href="#spGold"/></g></g>')
    if motion == "clash":
        layers.append('<g transform="translate(432,638)"><g class="mv-clash"><use href="#spClash" transform="scale(.72)"/></g></g>')
    return "".join(layers)


def build_live25d_scene_body(mode, size, motion, sprites_b64, sprites_meta, quote_pair, quotes_on, render_quote_pill):
    sm = SCALE_MULT.get(size, 0.96)
    calm = motion == "calm"

    def sp(key, mw, mh, ax, ay, cls, aura=None, opacity=None):
        eff_cls = "d25-l" if calm and ax < 432 else ("d25-r" if calm else cls)
        return sprite_node(
            sprites_b64[key],
            sprites_meta[key],
            mw * sm,
            mh * sm,
            ax,
            ay,
            eff_cls,
            aura_id=aura,
            opacity=opacity,
        )

    parts = []
    lq_anchor_x, lq_top_y = 78, 560
    rq_anchor_x, rq_top_y = 786, 560

    if mode == "patrol25d":
        parts.append(sp("hero_sanguinius", 72, 86, 62, 438, "mv-sang", "g25Gold"))
        parts.append(sp("hero_illidan", 78, 82, 74, 566, "mv-ill", "g25Fel"))
        parts.append(sp("hero_vegeta", 64, 78, 66, 684, "mv-veg-pat", "g25Purp"))
        parts.append(sp("hero_anti", 72, 82, 796, 466, "mv-anti-orb", "g25Cyan"))
        parts.append(sp("hero_gimi", 82, 84, 792, 684, "mv-gimi-pat", "g25Cyan"))
        parts.append(build_cross_spells_svg(motion, intense=False))
        lq_top_y = round(438 - 86 * sm, 1)
        rq_top_y = round(466 - 82 * sm, 1)

    elif mode == "nendo_chase":
        parts.append(sp("nendo_sanguinius", 68, 72, 58, 536, "mv-lant", "g25Gold"))
        parts.append(sp("nendo_gimi", 58, 74, 804, 686, "mv-sit", "g25Cyan"))
        parts.append(sp("nendo_anti", 60, 74, 820, 520, "mv-peek", "g25Purp"))
        parts.append(sp("nendo_vegeta", 56, 70, 64, 686, "mv-chase-v", "g25Purp"))
        parts.append(sp("nendo_illidan", 68, 70, 128, 686, "mv-chase-i", "g25Fel"))
        if not calm:
            parts.append('<g transform="translate(194,676)"><g class="mv-bug"><use href="#spBug"/></g></g>')
        if motion == "clash":
            parts.append(build_cross_spells_svg("clash", intense=False))
        lq_top_y = round(536 - 72 * sm, 1)
        rq_top_y = round(520 - 74 * sm, 1)

    elif mode == "spell_volley":
        parts.append(sp("hero_sanguinius", 74, 88, 62, 530, "mv-recoil-l", "g25Gold"))
        parts.append(sp("hero_illidan", 80, 82, 108, 608, "mv-recoil-l", "g25Fel"))
        parts.append(sp("hero_vegeta", 66, 82, 66, 686, "mv-recoil-l", "g25Purp"))
        parts.append(sp("hero_anti", 74, 82, 796, 548, "mv-recoil-r", "g25Purp"))
        parts.append(sp("hero_gimi", 86, 88, 782, 686, "mv-recoil-r", "g25Cyan"))
        parts.append(build_cross_spells_svg("active" if calm else motion, intense=True))
        lq_top_y = round(530 - 88 * sm, 1)
        rq_top_y = round(548 - 82 * sm, 1)

    elif mode == "roamers25d":
        parts.append(sp("hero_sanguinius", 82, 96, 90, 320, "mv-roam1", "g25Gold", opacity="0.42"))
        parts.append(sp("hero_illidan", 86, 90, 96, 510, "mv-roam2", "g25Fel", opacity="0.40"))
        parts.append(sp("hero_vegeta", 72, 86, 88, 682, "mv-roam3", "g25Purp", opacity="0.46"))
        parts.append(sp("hero_anti", 78, 86, 772, 360, "mv-roam5", "g25Purp", opacity="0.42"))
        parts.append(sp("hero_gimi", 88, 92, 768, 646, "mv-roam4", "g25Cyan", opacity="0.46"))
        if motion == "clash":
            parts.append(build_cross_spells_svg("clash", intense=False))
        lq_top_y = round(320 - 96 * sm, 1)
        rq_top_y = round(360 - 86 * sm, 1)

    elif mode == "rail25d":
        parts.append(sp("hero_sanguinius", 76, 90, 68, 466, "mv-sang", "g25Gold"))
        parts.append(sp("hero_illidan", 82, 86, 82, 586, "mv-ill", "g25Fel"))
        parts.append(sp("hero_vegeta", 66, 82, 68, 686, "d25-l", "g25Purp"))
        parts.append(sp("hero_gimi", 84, 88, 786, 650, "mv-fig8a", "g25Cyan"))
        parts.append(sp("hero_anti", 74, 84, 786, 580, "mv-fig8b", "g25Purp"))
        parts.append(build_cross_spells_svg(motion, intense=False))
        lq_top_y = round(466 - 90 * sm, 1)
        rq_top_y = round(540 - 84 * sm, 1)

    elif mode == "blade_clash":
        parts.append(sp("hero_vegeta", 64, 78, 56, 686, "mv-recoil-l", "g25Purp"))
        parts.append(sp("hero_anti", 72, 80, 804, 524, "mv-recoil-r", "g25Purp"))
        parts.append(sp("hero_sanguinius", 76, 90, 86, 598, "mv-dash-l2", "g25Gold"))
        parts.append(sp("hero_illidan", 82, 84, 108, 682, "mv-dash-l", "g25Fel"))
        parts.append(sp("hero_gimi", 86, 88, 764, 682, "mv-dash-r", "g25Cyan"))
        if not calm:
            parts.append('<g transform="translate(432,636)"><g class="mv-clash"><use href="#spClash"/></g></g>')
            parts.append(build_cross_spells_svg(motion, intense=False))
        lq_top_y = round(598 - 90 * sm, 1)
        rq_top_y = round(524 - 80 * sm, 1)

    elif mode == "hakai_duel":
        parts.append(sp("hero_sanguinius", 74, 86, 58, 536, "mv-sang", "g25Gold"))
        parts.append(sp("hero_illidan", 78, 82, 98, 616, "mv-recoil-l", "g25Fel"))
        parts.append(sp("hero_vegeta", 72, 88, 72, 686, "mv-recoil-l", "g25Purp"))
        parts.append(sp("hero_gimi", 84, 86, 796, 686, "mv-recoil-r", "g25Cyan"))
        parts.append(sp("hero_anti", 76, 86, 774, 580, "mv-anti-orb", "g25Purp"))
        parts.append(build_cross_spells_svg("clash" if motion != "calm" else "calm", intense=True))
        lq_top_y = round(536 - 86 * sm, 1)
        rq_top_y = round(556 - 86 * sm, 1)

    else:
        # nendo_spar
        parts.append(sp("nendo_sanguinius", 68, 72, 58, 540, "mv-lant", "g25Gold"))
        parts.append(sp("nendo_illidan", 68, 72, 102, 686, "mv-recoil-l", "g25Fel"))
        parts.append(sp("nendo_vegeta", 58, 72, 56, 686, "mv-recoil-l", "g25Purp"))
        parts.append(sp("nendo_gimi", 60, 74, 796, 686, "mv-sit", "g25Cyan"))
        parts.append(sp("nendo_anti", 62, 74, 766, 578, "mv-anti-orb", "g25Purp"))
        parts.append(build_cross_spells_svg("active" if calm else motion, intense=True))
        lq_top_y = round(540 - 72 * sm, 1)
        rq_top_y = round(578 - 74 * sm, 1)

    if quotes_on and quote_pair:
        lq, rq = quote_pair
        if lq:
            parts.append(render_quote_pill(lq[0], lq[1], lq_anchor_x, lq_top_y, "left"))
        if rq:
            parts.append(render_quote_pill(rq[0], rq[1], rq_anchor_x, rq_top_y, "right"))

    return "".join(parts)
