GIMI_DEFS = (
    '<radialGradient id="gAuraCyan" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0.22"/>'
    '<stop offset="56%" stop-color="#6366f1" stop-opacity="0.09"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="gRibGrad" x1="1" y1="0" x2="0" y2="0">'
    '<stop offset="0%" stop-color="#e0f2fe" stop-opacity="0.96"/>'
    '<stop offset="50%" stop-color="#38bdf8" stop-opacity="0.88"/>'
    '<stop offset="100%" stop-color="#a78bfa" stop-opacity="0.72"/></linearGradient>'
    '<g id="gCodeCard">'
    '<rect x="-26" y="-17" width="52" height="34" rx="5" fill="#0b1220" fill-opacity="0.88" stroke="#38bdf8" stroke-opacity="0.72" stroke-width="1.2"/>'
    '<rect x="-20" y="-10" width="22" height="3.2" rx="1.6" fill="#7dd3fc"/>'
    '<rect x="-20" y="-3" width="38" height="3" rx="1.5" fill="#34d399" fill-opacity="0.88"/>'
    '<rect x="-20" y="4" width="30" height="3" rx="1.5" fill="#e2e8f0" fill-opacity="0.58"/>'
    '<rect x="-20" y="10" width="16" height="2.6" rx="1.3" fill="#c084fc" fill-opacity="0.75"/>'
    "</g>"
    '<g id="gWarnCard">'
    '<rect x="-26" y="-17" width="52" height="34" rx="5" fill="#1e140b" fill-opacity="0.9" stroke="#f59e0b" stroke-opacity="0.82" stroke-width="1.2"/>'
    '<rect x="-20" y="-10" width="26" height="3.2" rx="1.6" fill="#fde047"/>'
    '<rect x="-20" y="-3" width="36" height="3" rx="1.5" fill="#fb923c" fill-opacity="0.88"/>'
    '<rect x="-20" y="4" width="24" height="3" rx="1.5" fill="#fef3c7" fill-opacity="0.6"/>'
    '<circle cx="15" cy="9" r="3.5" fill="#f59e0b"/>'
    "</g>"
    '<g id="gBulb">'
    '<circle r="15" fill="#38bdf8" fill-opacity="0.22"/>'
    '<circle cy="-2" r="8" fill="#fef9c3" stroke="#7dd3fc" stroke-width="1.4"/>'
    '<rect x="-3.6" y="5.5" width="7.2" height="4.2" rx="1.6" fill="#93c5fd"/>'
    '<path d="M0-15V-12M-12-2H-9M12-2H9M-9-11L-6.8-8.8M9-11L6.8-8.8" stroke="#fde047" stroke-width="1.6" stroke-linecap="round"/>'
    "</g>"
    '<g id="gBug">'
    '<ellipse cx="0" cy="0" rx="8" ry="6" fill="#ef4444"/>'
    '<circle cx="6" cy="-1" r="3" fill="#991b1b"/>'
    '<path d="M7-4L11-8M7-1L12-2M-5 4L-9 8M0 5L0 9M5 4L8 8" stroke="#fca5a5" stroke-width="1.5" stroke-linecap="round"/>'
    '<circle cx="-2" cy="-2" r="1.8" fill="#fee2e2"/>'
    "</g>"
    '<g id="gSpark">'
    '<path d="M0-12C1.4-2.8 2.8-1.4 12 0C2.8 1.4 1.4 2.8 0 12C-1.4 2.8-2.8 1.4-12 0C-2.8-1.4-1.4-2.8 0-12Z" fill="#e0f2fe"/>'
    "</g>"
    '<g id="gCheckRing">'
    '<circle r="18" fill="#10b981" fill-opacity="0.2" stroke="#34d399" stroke-width="2.2"/>'
    '<path d="M-7 0L-2 5.5L8-5.5" fill="none" stroke="#d1fae5" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    "</g>"
    '<g id="gZzz">'
    '<text x="-10" y="6" font-family="-apple-system,sans-serif" font-size="13" font-weight="800" fill="#7dd3fc">z</text>'
    '<text x="0" y="-4" font-family="-apple-system,sans-serif" font-size="16" font-weight="800" fill="#bae6fd">Z</text>'
    '<text x="12" y="-16" font-family="-apple-system,sans-serif" font-size="19" font-weight="800" fill="#e0f2fe">Z</text>'
    "</g>"
    '<g id="gConfetti">'
    '<circle cx="-26" cy="-16" r="3.4" fill="#fde047"/>'
    '<circle cx="24" cy="-18" r="3.2" fill="#34d399"/>'
    '<circle cx="-18" cy="14" r="3" fill="#38bdf8"/>'
    '<circle cx="28" cy="8" r="3.2" fill="#c084fc"/>'
    '<rect x="-6" y="-26" width="5" height="9" rx="2" fill="#7dd3fc" transform="rotate(24)"/>'
    '<rect x="12" y="-8" width="5" height="9" rx="2" fill="#fbbf24" transform="rotate(-18)"/>'
    '<rect x="-32" y="2" width="4.5" height="8" rx="2" fill="#f472b6" transform="rotate(32)"/>'
    "</g>"
    '<g id="gShieldFlash">'
    '<polygon points="0,-28 24,-14 24,14 0,28 -24,14 -24,-14" fill="#38bdf8" fill-opacity="0.22" stroke="#fde68a" stroke-width="2.2"/>'
    '<polygon points="0,-18 15,-9 15,9 0,18 -15,9 -15,-9" fill="none" stroke="#7dd3fc" stroke-width="1.4"/>'
    "</g>"
)


def _fit(wh, max_w, max_h):
    w, h = wh
    sc = min(max_w / max(w, 1), max_h / max(h, 1))
    return round(w * sc, 1), round(h * sc, 1)


def _fn(v):
    r = round(float(v), 2)
    return str(int(r)) if r == int(r) else str(r)


def _norm(wps):
    s = sorted(wps, key=lambda w: w[0])
    if s[0][0] > 0:
        s.insert(0, (0,) + s[0][1:])
    if s[-1][0] < 100:
        s.append((100,) + s[-1][1:])
    return s


def _actor_css(pref, wps):
    nw = _norm(wps)
    stops = "".join(
        f"{_fn(p)}%{{transform:translate({_fn(x)}px,{_fn(y)}px) rotate({_fn(r)}deg) scale({_fn(sx)},{_fn(sy)});opacity:{_fn(op)}}}"
        for p, x, y, r, sx, sy, _, op in nw
    )
    css = f".ga-{pref}{{animation:gk-{pref} var(--gcycle,16s) linear infinite}}@keyframes gk-{pref}{{{stops}}}"
    poses = []
    for wp in nw:
        if wp[6] not in poses:
            poses.append(wp[6])
    spans = {pk: [] for pk in poses}
    for i in range(len(nw) - 1):
        t0, t1, pk = nw[i][0], nw[i + 1][0], nw[i][6]
        if t1 > t0:
            if spans[pk] and abs(spans[pk][-1][1] - t0) < 1e-6:
                spans[pk][-1] = (spans[pk][-1][0], t1)
            else:
                spans[pk].append((t0, t1))
    pmap = {}
    for pidx, pk in enumerate(poses):
        pmap[pk] = pidx
        if len(poses) == 1:
            continue
        active0 = any(a <= 0 < b for a, b in spans[pk])
        ev = {0.0: 1 if active0 else 0}
        for a, b in spans[pk]:
            if a > 0:
                ev[round(a, 3)] = 1
            if b < 100:
                ev[round(b, 3)] = 0
        pstops = "".join(f"{_fn(t)}%{{opacity:{v}}}" for t, v in sorted(ev.items()))
        pstops += f"100%{{opacity:{1 if active0 else 0}}}"
        cn = f"gp-{pref}-{pidx}"
        css += f".{cn}{{animation:gk-{cn} var(--gcycle,16s) step-end infinite}}@keyframes gk-{cn}{{{pstops}}}"
    return css, poses, pmap


def _fx_css(pref, frames):
    s = sorted(frames, key=lambda f: f[0])
    if s[0][0] > 0:
        s.insert(0, (0,) + s[0][1:])
    if s[-1][0] < 100:
        s.append((100,) + s[-1][1:])
    stops = "".join(
        f"{_fn(p)}%{{transform:translate({_fn(x)}px,{_fn(y)}px) rotate({_fn(r)}deg) scale({_fn(sx)},{_fn(sy)});opacity:{_fn(op)}}}"
        for p, x, y, r, sx, sy, op in s
    )
    return f".gx-{pref}{{animation:gkx-{pref} var(--gcycle,16s) linear infinite}}@keyframes gkx-{pref}{{{stops}}}"


def _eval_lin(frames, pct):
    s = sorted(frames, key=lambda f: f[0])
    if pct <= s[0][0]:
        return s[0][1:]
    if pct >= s[-1][0]:
        return s[-1][1:]
    for i in range(len(s) - 1):
        a, b = s[i], s[i + 1]
        if a[0] <= pct <= b[0]:
            u = (pct - a[0]) / max(1e-6, b[0] - a[0])
            return tuple(a[j] + (b[j] - a[j]) * u for j in range(1, len(a)))
    return s[-1][1:]


def _eval_actor(wps, pct):
    nw = _norm(wps)
    if pct <= nw[0][0]:
        _, x, y, r, sx, sy, pk, op = nw[0]
        return x, y, r, sx, sy, pk, op
    if pct >= nw[-1][0]:
        _, x, y, r, sx, sy, pk, op = nw[-1]
        return x, y, r, sx, sy, pk, op
    for i in range(len(nw) - 1):
        a, b = nw[i], nw[i + 1]
        if a[0] <= pct <= b[0]:
            u = (pct - a[0]) / max(1e-6, b[0] - a[0])
            return (
                a[1] + (b[1] - a[1]) * u,
                a[2] + (b[2] - a[2]) * u,
                a[3] + (b[3] - a[3]) * u,
                a[4] + (b[4] - a[4]) * u,
                a[5] + (b[5] - a[5]) * u,
                a[6],
                a[7] + (b[7] - a[7]) * u,
            )
    _, x, y, r, sx, sy, pk, op = nw[-1]
    return x, y, r, sx, sy, pk, op


def _gimi_spec(mode, sz_cfg):
    sw = sz_cfg["single_w"] * 1.08
    sh = sz_cfg["single_h"] * 1.08
    cw = round(sw * 0.44, 1)
    ch = round(sh * 0.44, 1)
    actors = []
    fxs = []
    ribbon = None
    q_x, q_y = 758.0, round(716.0 - sh, 1)
    ry = 718

    if mode == "coder_life":
        gimi = [
            (0, 766, ry, 0, 1, 1, "gimi_coder", 1),
            (10, 760, ry - 6, -1.5, 1, 1, "gimi_coder", 1),
            (20, 766, ry, 0, 1, 1, "gimi_coder", 1),
            (20.2, 756, ry - 2, -1, 1, 1, "gimi_glasses", 1),
            (30, 750, ry - 6, -2, 1, 1, "gimi_glasses", 1),
            (38, 752, ry - 2, -1, 1, 1, "gimi_glasses", 1),
            (38.2, 754, ry - 2, -1, -1, 1, "gimi_aha", 1),
            (46, 764, ry - 14, -2.5, -1, 1, "gimi_aha", 1),
            (54, 766, ry, 0, -1, 1, "gimi_aha", 1),
            (54.2, 766, ry, 0, 1, 1, "gimi_cheer", 1),
            (59, 764, ry - 18, -2, 1, 1, "gimi_cheer", 1),
            (63, 766, ry - 4, 0, 1, 1, "gimi_cheer", 1),
            (67, 768, ry - 14, 2, 1, 1, "gimi_cheer", 1),
            (72, 772, ry, 0, 1, 1, "gimi_boba", 1),
            (80, 772, ry - 5, 1, 1, 1, "gimi_boba", 1),
            (86, 770, ry, 0, 1, 1, "gimi_boba", 1),
            (86.2, 768, ry, 0, 1, 1, "gimi_wave", 1),
            (92, 762, ry - 7, -1.5, 1, 1, "gimi_wave", 1),
            (99.8, 766, ry, 0, 1, 1, "gimi_coder", 1),
        ]
        actors.append(("g", gimi, sw, sh, "gAuraCyan"))
        fxs.append(("fx", "cd", "gCodeCard", [
            (0, 680, 616, -4, 0.9, 0.9, 0.9),
            (18, 676, 604, -1, 0.96, 0.96, 0.96),
            (38, 680, 614, -4, 0.9, 0.9, 0.85),
            (50, 678, 608, 0, 0.98, 0.98, 0.98),
            (70, 680, 616, -4, 0.85, 0.85, 0),
            (100, 680, 616, -4, 0.9, 0.9, 0.9),
        ]))
        fxs.append(("fx", "wn", "gWarnCard", [
            (0, 822, 594, 4, 0.72, 0.72, 0),
            (18, 822, 594, 4, 0.72, 0.72, 0),
            (22, 814, 584, 2, 0.86, 0.86, 0.96),
            (37, 816, 590, 4, 0.84, 0.84, 0.92),
            (40, 822, 594, 4, 0.3, 0.3, 0),
            (100, 822, 594, 4, 0.3, 0.3, 0),
        ]))
        fxs.append(("fx", "bulb", "gBulb", [
            (0, 804, round(ry - sh * 0.9, 1), 0, 0.2, 0.2, 0),
            (37, 804, round(ry - sh * 0.9, 1), 0, 0.2, 0.2, 0),
            (41, 802, round(ry - sh * 1.04, 1), 0, 1.2, 1.2, 1),
            (52, 804, round(ry - sh * 1.0, 1), 6, 1.02, 1.02, 0.98),
            (55, 804, round(ry - sh * 0.9, 1), 0, 0.2, 0.2, 0),
            (100, 804, round(ry - sh * 0.9, 1), 0, 0.2, 0.2, 0),
        ]))
        fxs.append(("fx", "cnf", "gConfetti", [
            (0, 766, 586, 0, 0.3, 0.3, 0),
            (54, 766, 586, 0, 0.3, 0.3, 0),
            (59, 766, 564, 8, 1.24, 1.24, 1),
            (70, 766, 610, 26, 1.36, 1.36, 0),
            (100, 766, 610, 26, 0.3, 0.3, 0),
        ]))

    elif mode == "roam_tour":
        gimi = [
            (0, 766, ry, 0, 1, 1, "gimi_wave", 1),
            (7, 760, ry - 7, -1.5, 1, 1, "gimi_wave", 1),
            (14, 766, ry - 3, 0, 1, 1, "gimi_wave", 1),
            (14.2, 766, ry - 14, -5, 1, 1, "gimi_glide", 1),
            (28, 560, 682, -5, 1, 1, "gimi_glide", 1),
            (28.2, 560, ry, 0, 1, 1, "gimi_magnify", 1),
            (35, 552, ry - 5, -2.5, 1, 1, "gimi_magnify", 1),
            (42, 558, ry - 2, -1, 1, 1, "gimi_magnify", 1),
            (42.2, 550, 680, -4, 1, 1, "gimi_glide", 1),
            (49, 432, 682, -3, 1, 1, "gimi_glide", 1),
            (49.2, 432, 696, 0, 0.72, 0.72, "gimi_peek", 1),
            (55, 432, 686, -1.5, 0.74, 0.74, "gimi_peek", 1),
            (62, 432, 694, 1, 0.72, 0.72, "gimi_peek", 1),
            (62.2, 422, 678, -6, 1, 1, "gimi_glide", 1),
            (70, 114, 690, -3, 1, 1, "gimi_glide", 1),
            (70.2, 112, 696, 0, 0.88, 0.88, "gimi_shush", 1),
            (75, 108, 690, -2.5, 0.88, 0.88, "gimi_shush", 1),
            (80, 112, 694, -1, 0.88, 0.88, "gimi_shush", 1),
            (80.2, 118, 678, 5, -1, 1, "gimi_glide", 1),
            (88.8, 766, 702, 0, -1, 1, "gimi_glide", 1),
            (89, 766, ry, 0, 1, 1, "gimi_stretch", 1),
            (92.5, 766, ry - 10, 0, 1, 1, "gimi_stretch", 1),
            (95, 766, ry - 2, 0, 1, 1, "gimi_stretch", 1),
            (95.2, 766, ry, 0, 1, 1, "gimi_boba", 1),
            (100, 766, ry, 0, 1, 1, "gimi_boba", 1),
        ]
        actors.append(("g", gimi, sw, sh, "gAuraCyan"))
        fxs.append(("fx", "cd", "gCodeCard", [
            (0, 492, 622, -3, 0.85, 0.85, 0),
            (27, 492, 622, -3, 0.85, 0.85, 0),
            (30, 492, 612, -2, 0.94, 0.94, 0.96),
            (41, 492, 620, -3, 0.9, 0.9, 0.92),
            (44, 492, 622, -3, 0.3, 0.3, 0),
            (100, 492, 622, -3, 0.3, 0.3, 0),
        ]))
        fxs.append(("fx", "shh", "gSpark", [
            (0, 62, 624, 0, 0.2, 0.2, 0),
            (70, 62, 624, 0, 0.2, 0.2, 0),
            (74, 42, 614, 16, 1.35, 1.35, 0.98),
            (80, 28, 606, 36, 0.3, 0.3, 0),
            (100, 28, 606, 0, 0.2, 0.2, 0),
        ]))

    elif mode == "chibi_squad":
        gimi = [
            (0, 772, ry, 0, 1, 1, "gimi_glasses", 1),
            (11, 762, ry - 5, -1.5, 1, 1, "gimi_glasses", 1),
            (22, 756, ry - 3, -1, 1, 1, "gimi_glasses", 1),
            (22.2, 754, ry - 5, -1.5, 1, 1, "gimi_tablet", 1),
            (40, 748, ry - 8, -2, 1, 1, "gimi_tablet", 1),
            (58, 764, ry - 3, 0, 1, 1, "gimi_tablet", 1),
            (58.2, 768, ry, 0, 1, 1, "gimi_cheer", 1),
            (65, 768, ry - 16, -2, 1, 1, "gimi_cheer", 1),
            (72, 766, ry - 3, 0, 1, 1, "gimi_cheer", 1),
            (72.2, 764, ry - 8, -1, 1, 1, "gimi_juggle", 1),
            (80, 758, ry - 12, 1.5, 1, 1, "gimi_juggle", 1),
            (88, 768, ry - 3, 0, 1, 1, "gimi_juggle", 1),
            (88.2, 772, ry, 0, 1, 1, "gimi_wave", 1),
            (94, 766, ry - 6, -1, 1, 1, "gimi_wave", 1),
            (100, 772, ry, 0, 1, 1, "gimi_wave", 1),
        ]
        ch_a = [
            (0, 170, 686, 0, -1, 1, "chibi_chase", 1),
            (18, 420, 682, -6, -1, 1, "chibi_chase", 1),
            (18.2, 420, 682, -6, 1, 1, "chibi_chase", 1),
            (32, 290, 684, 6, 1, 1, "chibi_chase", 1),
            (38, 318, 676, 0, 1, 1, "chibi_chase", 1),
            (42, 318, 676, 0, 0.3, 0.3, "chibi_chase", 0),
            (66, 650, 660, 0, 0.3, 0.3, "chibi_chase", 0),
            (70, 648, 650, -6, -1, 1, "chibi_chase", 1),
            (84, 642, 640, 6, -1, 1, "chibi_chase", 1),
            (92, 170, 686, 0, -1, 1, "chibi_chase", 0),
            (100, 170, 686, 0, -1, 1, "chibi_chase", 1),
        ]
        ch_b = [
            (0, 318, 676, 0, 0.3, 0.3, "chibi_check", 0),
            (38, 318, 676, 0, 0.3, 0.3, "chibi_check", 0),
            (41, 326, 664, -4, 1, 1, "chibi_check", 1),
            (58, 702, 646, 2, 1, 1, "chibi_check", 1),
            (74, 694, 636, -6, 1, 1, "chibi_check", 1),
            (86, 694, 646, 0, 0.3, 0.3, "chibi_check", 0),
            (100, 318, 676, 0, 0.3, 0.3, "chibi_check", 0),
        ]
        actors.append(("g", gimi, sw, sh, "gAuraCyan"))
        actors.append(("ca", ch_a, cw, ch, None))
        actors.append(("cb", ch_b, cw, ch, None))
        fxs.append(("fx", "bug", "gBug", [
            (0, 232, 672, 0, 1, 1, 1),
            (18, 494, 668, 0, 1, 1, 1),
            (18.2, 494, 668, 0, -1, 1, 1),
            (37, 322, 668, 0, -1, 1, 1),
            (40, 318, 668, 0, 0.2, 0.2, 0),
            (100, 232, 672, 0, 1, 1, 1),
        ]))
        fxs.append(("fx", "chk", "gCheckRing", [
            (0, 720, 626, 0, 0.2, 0.2, 0),
            (57, 720, 626, 0, 0.2, 0.2, 0),
            (61, 720, 624, 0, 1.24, 1.24, 1),
            (72, 720, 616, 0, 0.3, 0.3, 0),
            (100, 720, 620, 0, 0.2, 0.2, 0),
        ]))

    elif mode == "boba_juggle":
        gimi = [
            (0, 766, ry, 0, 1, 1, "gimi_coder", 1),
            (11, 756, ry - 5, -1.5, 1, 1, "gimi_coder", 1),
            (22, 764, ry - 2, 0, 1, 1, "gimi_coder", 1),
            (22.2, 764, ry - 2, 0, 1, 1, "gimi_stretch", 1),
            (29, 766, ry - 12, 0, 1, 1, "gimi_stretch", 1),
            (36, 756, ry - 4, -1, 1, 1, "gimi_stretch", 1),
            (36.2, 752, ry - 2, -1, 1, 1, "gimi_boba", 1),
            (46, 738, ry - 4, -1.5, 1, 1, "gimi_boba", 1),
            (56, 744, ry - 2, 0, 1, 1, "gimi_boba", 1),
            (56.2, 748, ry - 4, 0, 1, 1, "gimi_juggle", 1),
            (67, 756, ry - 14, 1.5, 1, 1, "gimi_juggle", 1),
            (78, 764, ry - 4, 0, 1, 1, "gimi_juggle", 1),
            (78.2, 764, ry - 2, -1, -1, 1, "gimi_aha", 1),
            (85, 768, ry - 16, -2.5, -1, 1, "gimi_aha", 1),
            (92, 766, ry - 2, 0, -1, 1, "gimi_aha", 1),
            (92.2, 766, ry, 0, 1, 1, "gimi_coder", 1),
            (100, 766, ry, 0, 1, 1, "gimi_coder", 1),
        ]
        actors.append(("g", gimi, sw, sh, "gAuraCyan"))
        fxs.append(("fx", "cd", "gCodeCard", [
            (0, 682, 616, -4, 0.9, 0.9, 0.92),
            (20, 678, 604, -1, 0.96, 0.96, 0.94),
            (26, 682, 616, -4, 0.3, 0.3, 0),
            (92, 682, 616, -4, 0.3, 0.3, 0),
            (96, 682, 610, -3, 0.92, 0.92, 0.94),
            (100, 682, 616, -4, 0.9, 0.9, 0.92),
        ]))
        fxs.append(("fx", "sp", "gSpark", [
            (0, 720, 610, 0, 0.2, 0.2, 0),
            (56, 718, 608, 0, 0.2, 0.2, 0),
            (63, 698, 586, 18, 1.05, 1.05, 0.98),
            (71, 742, 578, 36, 1.0, 1.0, 0.96),
            (79, 720, 608, 54, 0.2, 0.2, 0),
            (100, 720, 610, 0, 0.2, 0.2, 0),
        ]))
        fxs.append(("fx", "bulb", "gBulb", [
            (0, 804, round(ry - sh * 0.9, 1), 0, 0.2, 0.2, 0),
            (77, 804, round(ry - sh * 0.9, 1), 0, 0.2, 0.2, 0),
            (81, 804, round(ry - sh * 1.04, 1), 0, 1.2, 1.2, 1),
            (91, 804, round(ry - sh * 0.99, 1), 6, 1.02, 1.02, 0.98),
            (93, 804, round(ry - sh * 0.9, 1), 0, 0.2, 0.2, 0),
            (100, 804, round(ry - sh * 0.9, 1), 0, 0.2, 0.2, 0),
        ]))

    elif mode == "ribbon_referee":
        gimi = [
            (0, 774, ry, 0, 1, 1, "gimi_tablet", 1),
            (8, 764, ry - 6, -1.5, 1, 1, "gimi_tablet", 1),
            (16, 754, ry - 2, -1, 1, 1, "gimi_tablet", 1),
            (16.2, 752, ry - 2, -1, 1, 1, "gimi_magnify", 1),
            (23, 746, ry - 4, -2.5, 1, 1, "gimi_magnify", 1),
            (30, 756, ry - 2, -1, 1, 1, "gimi_magnify", 1),
            (30.2, 762, ry - 2, 0, 1, 1, "gimi_ribbon", 1),
            (44, 764, ry - 8, -1.5, 1, 1, "gimi_ribbon", 1),
            (58, 754, ry - 2, 0, 1, 1, "gimi_ribbon", 1),
            (58.2, 742, 696, 0, 0.88, 0.88, "gimi_shush", 1),
            (65, 726, 694, -2.5, 0.88, 0.88, "gimi_shush", 1),
            (72, 748, 696, -1, 0.88, 0.88, "gimi_shush", 1),
            (72.2, 764, ry, 0, 1, 1, "gimi_wave", 1),
            (79, 770, ry - 7, 1, 1, 1, "gimi_wave", 1),
            (86, 772, ry - 2, 0, 1, 1, "gimi_wave", 1),
            (86.2, 772, ry, 0, 1, 1, "gimi_boba", 1),
            (93, 772, ry - 5, 1, 1, 1, "gimi_boba", 1),
            (100, 774, ry, 0, 1, 1, "gimi_boba", 1),
        ]
        actors.append(("g", gimi, sw * 1.38, sh, "gAuraCyan"))
        ribbon = (
            "M684 616 C590 590 486 654 366 616 C244 578 138 634 46 604",
            [(0, 920, 0), (30, 920, 0), (39, 0, 1), (56, 0, 1), (60, 920, 0), (100, 920, 0)],
        )
        fxs.append(("fx", "orb", "gSpark", [
            (0, 44, 604, 0, 0.2, 0.2, 0),
            (38, 44, 604, 0, 0.2, 0.2, 0),
            (42, 44, 604, 14, 1.55, 1.55, 1),
            (56, 44, 604, 38, 1.25, 1.25, 0.92),
            (62, 44, 604, 52, 0.2, 0.2, 0),
            (100, 44, 604, 0, 0.2, 0.2, 0),
        ]))

    elif mode == "ribbon_patrol":
        gimi = [
            (0, 772, ry, 0, 1, 1, "gimi_glasses", 1),
            (8, 762, ry - 5, -1.5, 1, 1, "gimi_glasses", 1),
            (16, 768, ry - 2, 0, 1, 1, "gimi_glasses", 1),
            (16.2, 766, ry - 2, 0, 1, 1, "gimi_ribbon", 1),
            (29, 764, ry - 8, -1.5, 1, 1, "gimi_ribbon", 1),
            (42, 760, ry - 3, -1, 1, 1, "gimi_ribbon", 1),
            (42.2, 760, 688, -4, 1, 1, "gimi_glide", 1),
            (54, 480, 682, -4, 1, 1, "gimi_glide", 1),
            (54.2, 480, ry, 0, 1, 1, "gimi_magnify", 1),
            (60, 472, ry - 5, -2.5, 1, 1, "gimi_magnify", 1),
            (66, 476, ry - 2, 0, 1, 1, "gimi_magnify", 1),
            (66.2, 432, 696, 0, 0.72, 0.72, "gimi_peek", 1),
            (72, 432, 686, -1.5, 0.74, 0.74, "gimi_peek", 1),
            (78, 432, 694, 0, 0.72, 0.72, "gimi_peek", 1),
            (78.2, 440, 682, 4, -1, 1, "gimi_glide", 1),
            (88.8, 772, 702, 0, -1, 1, "gimi_glide", 1),
            (89, 772, ry, 0, 1, 1, "gimi_cheer", 1),
            (94, 770, ry - 16, -2, 1, 1, "gimi_cheer", 1),
            (100, 772, ry, 0, 1, 1, "gimi_cheer", 1),
        ]
        actors.append(("g", gimi, sw * 1.38, sh, "gAuraCyan"))
        ribbon = (
            "M684 616 C590 590 486 654 366 616 C244 578 138 634 46 604",
            [(0, 920, 0), (16, 920, 0), (24, 0, 1), (40, 0, 1), (44, 920, 0), (100, 920, 0)],
        )
        fxs.append(("fx", "sh", "gShieldFlash", [
            (0, 48, 604, 0, 0.2, 0.2, 0),
            (23, 48, 604, 0, 0.2, 0.2, 0),
            (27, 48, 604, 0, 1.26, 1.26, 1),
            (40, 48, 604, 0, 1.12, 1.12, 0.92),
            (44, 48, 604, 0, 0.3, 0.3, 0),
            (100, 48, 604, 0, 0.2, 0.2, 0),
        ]))

    elif mode == "night_cozy":
        gimi = [
            (0, 766, ry, 0, 1, 1, "gimi_glasses", 1),
            (9, 758, ry - 5, -1.5, 1, 1, "gimi_glasses", 1),
            (18, 766, ry - 2, 0, 1, 1, "gimi_glasses", 1),
            (18.2, 766, ry, 0, 1, 1, "gimi_stretch", 1),
            (24, 766, ry - 10, 0, 1, 1, "gimi_stretch", 1),
            (30, 762, ry - 3, 0, 1, 1, "gimi_stretch", 1),
            (30.2, 760, 696, 0, 0.72, 0.72, "gimi_nap", 1),
            (44, 760, 691, -1, 0.73, 0.73, "gimi_nap", 1),
            (58, 760, 696, 0, 0.72, 0.72, "gimi_nap", 1),
            (58.2, 764, ry, 0, -1, 1, "gimi_aha", 1),
            (64, 766, ry - 16, -2.5, -1, 1, "gimi_aha", 1),
            (70, 766, ry - 2, 0, -1, 1, "gimi_aha", 1),
            (70.2, 766, ry, 0, 1, 1, "gimi_coder", 1),
            (77, 758, ry - 5, -1.5, 1, 1, "gimi_coder", 1),
            (84, 766, ry - 2, 0, 1, 1, "gimi_coder", 1),
            (84.2, 768, ry, 0, 1, 1, "gimi_boba", 1),
            (89, 770, ry - 5, 1, 1, 1, "gimi_boba", 1),
            (93, 768, ry, 0, 1, 1, "gimi_boba", 1),
            (93.2, 766, ry, 0, 1, 1, "gimi_wave", 1),
            (100, 766, ry, 0, 1, 1, "gimi_wave", 1),
        ]
        actors.append(("g", gimi, sw, sh, "gAuraCyan"))
        fxs.append(("fx", "cd", "gCodeCard", [
            (0, 682, 616, -4, 0.9, 0.9, 0.88),
            (16, 678, 604, -1, 0.96, 0.96, 0.92),
            (22, 682, 616, -4, 0.3, 0.3, 0),
            (70, 682, 616, -4, 0.3, 0.3, 0),
            (74, 680, 610, -2, 0.94, 0.94, 0.96),
            (85, 682, 616, -4, 0.3, 0.3, 0),
            (100, 682, 616, -4, 0.3, 0.3, 0),
        ]))
        fxs.append(("fx", "zz", "gZzz", [
            (0, 814, 640, 0, 0.3, 0.3, 0),
            (30, 814, 640, 0, 0.3, 0.3, 0),
            (36, 818, 618, 0, 1.05, 1.05, 0.96),
            (46, 822, 598, 0, 1.18, 1.18, 0.92),
            (57, 826, 578, 0, 1.28, 1.28, 0),
            (100, 826, 578, 0, 0.3, 0.3, 0),
        ]))
        fxs.append(("fx", "bulb", "gBulb", [
            (0, 804, round(ry - sh * 0.9, 1), 0, 0.2, 0.2, 0),
            (57.8, 804, round(ry - sh * 0.9, 1), 0, 0.2, 0.2, 0),
            (61, 804, round(ry - sh * 1.04, 1), 0, 1.2, 1.2, 1),
            (69, 804, round(ry - sh * 0.99, 1), 6, 1.02, 1.02, 0.96),
            (71, 804, round(ry - sh * 0.9, 1), 0, 0.2, 0.2, 0),
            (100, 804, round(ry - sh * 0.9, 1), 0, 0.2, 0.2, 0),
        ]))

    else:
        gimi = [
            (0, 768, ry, 0, 1, 1, "gimi_magnify", 1),
            (9, 756, ry - 5, -2, 1, 1, "gimi_magnify", 1),
            (18, 766, ry - 2, 0, 1, 1, "gimi_magnify", 1),
            (18.2, 768, ry, 0, 1, 1, "gimi_cheer", 1),
            (25, 766, ry - 18, -2, 1, 1, "gimi_cheer", 1),
            (31, 768, ry - 4, 0, 1, 1, "gimi_cheer", 1),
            (37, 770, ry - 14, 2, 1, 1, "gimi_cheer", 1),
            (42, 766, ry - 2, 0, 1, 1, "gimi_cheer", 1),
            (42.2, 764, ry - 4, 0, 1, 1, "gimi_juggle", 1),
            (55, 756, ry - 10, -1.5, 1, 1, "gimi_juggle", 1),
            (68, 768, ry - 3, 0, 1, 1, "gimi_juggle", 1),
            (68.2, 772, ry, 0, 1, 1, "gimi_boba", 1),
            (76, 772, ry - 5, 1, 1, 1, "gimi_boba", 1),
            (84, 770, ry, 0, 1, 1, "gimi_boba", 1),
            (84.2, 768, ry, 0, 1, 1, "gimi_wave", 1),
            (92, 762, ry - 6, -1.5, 1, 1, "gimi_wave", 1),
            (100, 772, ry, 0, 1, 1, "gimi_wave", 1),
        ]
        ch_a = [
            (0, 160, 686, 0, -1, 1, "chibi_chase", 0),
            (20, 160, 686, 0, -1, 1, "chibi_chase", 1),
            (46, 636, 650, -6, -1, 1, "chibi_chase", 1),
            (64, 636, 636, 6, -1, 1, "chibi_chase", 1),
            (72, 636, 650, 0, 0.3, 0.3, "chibi_chase", 0),
            (100, 160, 686, 0, -1, 1, "chibi_chase", 0),
        ]
        ch_b = [
            (0, 220, 686, 0, 1, 1, "chibi_check", 0),
            (24, 220, 686, 0, 1, 1, "chibi_check", 1),
            (50, 696, 646, 4, 1, 1, "chibi_check", 1),
            (68, 692, 632, -6, 1, 1, "chibi_check", 1),
            (76, 692, 646, 0, 0.3, 0.3, "chibi_check", 0),
            (100, 220, 686, 0, 1, 1, "chibi_check", 0),
        ]
        actors.append(("g", gimi, sw, sh, "gAuraCyan"))
        actors.append(("ca", ch_a, cw, ch, None))
        actors.append(("cb", ch_b, cw, ch, None))
        fxs.append(("fx", "cnf", "gConfetti", [
            (0, 772, 586, 0, 0.3, 0.3, 0),
            (18, 772, 586, 0, 0.3, 0.3, 0),
            (24, 772, 562, 8, 1.28, 1.28, 1),
            (40, 772, 616, 26, 1.4, 1.4, 0),
            (100, 772, 616, 26, 0.3, 0.3, 0),
        ]))
        fxs.append(("fx", "chk", "gCheckRing", [
            (0, 718, 622, 0, 0.2, 0.2, 0),
            (49, 718, 622, 0, 0.2, 0.2, 0),
            (54, 718, 620, 0, 1.24, 1.24, 1),
            (66, 718, 616, 0, 0.3, 0.3, 0),
            (100, 718, 616, 0, 0.2, 0.2, 0),
        ]))

    return actors, fxs, ribbon, q_x, q_y


def _mirror_spec(actors, fxs, ribbon, q_x):
    m_actors = []
    for pref, wps, mw, mh, aura_id in actors:
        mwps = [
            (p, round(864.0 - x, 1), y, round(-r, 2), round(-sx, 2), sy, pk, op)
            for p, x, y, r, sx, sy, pk, op in wps
        ]
        m_actors.append((pref, mwps, mw, mh, aura_id))
    m_fxs = []
    for kind, pref, href, frames in fxs:
        mframes = [
            (p, round(864.0 - x, 1), y, round(-r, 2), sx, sy, op)
            for p, x, y, r, sx, sy, op in frames
        ]
        m_fxs.append((kind, pref, href, mframes))
    m_ribbon = None
    if ribbon is not None:
        _, rframes = ribbon
        m_ribbon = ("M180 616 C274 590 378 654 498 616 C620 578 726 634 818 604", rframes)
    return m_actors, m_fxs, m_ribbon, round(864.0 - q_x, 1)


def build_gimi_scene(mode, sz_cfg, gimi_meta, gimi_b64, side="right"):
    actors, fxs, ribbon, q_x, q_y = _gimi_spec(mode, sz_cfg)
    if side == "left":
        actors, fxs, ribbon, q_x = _mirror_spec(actors, fxs, ribbon, q_x)
    css_parts = []
    svg_parts = []

    if ribbon is not None:
        d_path, rframes = ribbon
        stops = "".join(f"{_fn(p)}%{{stroke-dashoffset:{_fn(off)};opacity:{_fn(op)}}}" for p, off, op in rframes)
        css_parts.append(f".g-rib{{animation:gk-rib var(--gcycle,16s) linear infinite}}@keyframes gk-rib{{{stops}}}")
        svg_parts.append(
            f'<path class="g-rib" d="{d_path}" fill="none" stroke="url(#gRibGrad)" stroke-width="5.2" stroke-linecap="round" '
            'stroke-dasharray="920" stroke-dashoffset="920" opacity="0"/>'
        )
        svg_parts.append(
            f'<path class="g-rib" d="{d_path}" fill="none" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round" '
            'stroke-dasharray="920" stroke-dashoffset="920" opacity="0"/>'
        )

    for _, pref, href, frames in fxs:
        css_parts.append(_fx_css(pref, frames))
        f0 = frames[0]
        tr0 = f' transform="translate({_fn(f0[1])},{_fn(f0[2])}) rotate({_fn(f0[3])}) scale({_fn(f0[4])},{_fn(f0[5])})"'
        svg_parts.append(f'<g class="gx-{pref}" opacity="{_fn(f0[6])}"{tr0}><use href="#{href}"/></g>')

    for pref, wps, mw, mh, aura_id in actors:
        acss, poses, pmap = _actor_css(pref, wps)
        css_parts.append(acss)
        nw0 = _norm(wps)[0]
        _, x0, y0, r0, sx0, sy0, init_pose, op0 = nw0
        tr0 = f' transform="translate({_fn(x0)},{_fn(y0)}) rotate({_fn(r0)}) scale({_fn(sx0)},{_fn(sy0)})"'
        imgs = []
        for pk in poses:
            dw, dh = _fit(gimi_meta[pk], mw, mh)
            href = f"data:image/webp;base64,{gimi_b64[pk]}"
            if len(poses) == 1:
                imgs.append(f'<image x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" width="{dw}" height="{dh}" href="{href}"/>')
            else:
                pidx = pmap[pk]
                op = 1 if pk == init_pose else 0
                imgs.append(
                    f'<image class="gp-{pref}-{pidx}" opacity="{op}" x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" '
                    f'width="{dw}" height="{dh}" href="{href}"/>'
                )
        aura = f'<ellipse cx="0" cy="{round(-mh * 0.48, 1)}" rx="{round(mw * 0.58, 1)}" ry="{round(mh * 0.5, 1)}" fill="url(#{aura_id})"/>' if aura_id else ""
        svg_parts.append(f'<g class="ga-{pref}" opacity="{_fn(op0)}"{tr0}>{aura}{"".join(imgs)}</g>')

    return "".join(css_parts), "".join(svg_parts), q_x, q_y


def render_gimi_snapshot_svg(mode, t_frac, sz_cfg, gimi_meta, gimi_b64, img_mime="image/webp", side="right"):
    pct = (t_frac % 1.0) * 100.0
    actors, fxs, ribbon, q_x, _ = _gimi_spec(mode, sz_cfg)
    if side == "left":
        actors, fxs, ribbon, _ = _mirror_spec(actors, fxs, ribbon, q_x)
    parts = []
    if ribbon is not None:
        d_path, rframes = ribbon
        off, op = _eval_lin(rframes, pct)
        if op > 0.02:
            parts.append(
                f'<path d="{d_path}" fill="none" stroke="url(#gRibGrad)" stroke-width="5.2" stroke-linecap="round" '
                f'stroke-dasharray="920" stroke-dashoffset="{_fn(off)}" opacity="{_fn(op)}"/>'
            )
    for _, pref, href, frames in fxs:
        x, y, r, sx, sy, op = _eval_lin(frames, pct)
        if op > 0.02:
            parts.append(
                f'<g opacity="{_fn(op)}" transform="translate({_fn(x)},{_fn(y)}) rotate({_fn(r)}) scale({_fn(sx)},{_fn(sy)})"><use href="#{href}"/></g>'
            )
    for pref, wps, mw, mh, aura_id in actors:
        x, y, r, sx, sy, pk, op = _eval_actor(wps, pct)
        if op <= 0.02:
            continue
        dw, dh = _fit(gimi_meta[pk], mw, mh)
        href = f"data:{img_mime};base64,{gimi_b64[pk]}"
        aura = f'<ellipse cx="0" cy="{round(-mh * 0.48, 1)}" rx="{round(mw * 0.58, 1)}" ry="{round(mh * 0.5, 1)}" fill="url(#{aura_id})"/>' if aura_id else ""
        parts.append(
            f'<g opacity="{_fn(op)}" transform="translate({_fn(x)},{_fn(y)}) rotate({_fn(r)}) scale({_fn(sx)},{_fn(sy)})">'
            f'{aura}<image x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" width="{dw}" height="{dh}" href="{href}"/></g>'
        )
    return "".join(parts)
