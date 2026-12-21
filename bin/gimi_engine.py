import math

GIMI_DEFS = (
    '<radialGradient id="gAuraCyan" cx="50%" cy="50%" r="50%">'
    '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0.22"/>'
    '<stop offset="56%" stop-color="#6366f1" stop-opacity="0.09"/>'
    '<stop offset="100%" stop-color="#0e0e11" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="gBubFill" cx="34%" cy="30%" r="65%">'
    '<stop offset="0%" stop-color="#e0f2fe" stop-opacity="0.38"/>'
    '<stop offset="58%" stop-color="#38bdf8" stop-opacity="0.18"/>'
    '<stop offset="100%" stop-color="#a78bfa" stop-opacity="0.24"/></radialGradient>'
    '<linearGradient id="gRibGrad" x1="1" y1="0" x2="0" y2="0">'
    '<stop offset="0%" stop-color="#e0f2fe" stop-opacity="0.96"/>'
    '<stop offset="50%" stop-color="#38bdf8" stop-opacity="0.88"/>'
    '<stop offset="100%" stop-color="#a78bfa" stop-opacity="0.72"/></linearGradient>'
    '<g id="gCodeCard">'
    '<rect x="-26" y="-17" width="52" height="34" rx="5" fill="#0b1220" fill-opacity="0.88" stroke="#38bdf8" stroke-opacity="0.72" stroke-width="1.2"/>'
    '<rect x="-20" y="-10" width="22" height="3.2" rx="1.6" fill="#7dd3fc"/>'
    '<rect x="-20" y="-3" width="38" height="3" rx="1.5" fill="#34d399" fill-opacity="0.85"/>'
    '<rect x="-20" y="4" width="30" height="3" rx="1.5" fill="#e2e8f0" fill-opacity="0.58"/>'
    '<rect x="-20" y="10" width="16" height="2.6" rx="1.3" fill="#c084fc" fill-opacity="0.75"/>'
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
    css = f".ga-{pref}{{animation:gk-{pref} var(--gcycle,9s) linear infinite}}@keyframes gk-{pref}{{{stops}}}"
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
        css += f".{cn}{{animation:gk-{cn} var(--gcycle,9s) step-end infinite}}@keyframes gk-{cn}{{{pstops}}}"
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
    return f".gx-{pref}{{animation:gkx-{pref} var(--gcycle,9s) linear infinite}}@keyframes gkx-{pref}{{{stops}}}"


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

    if mode == "holo_coder":
        gimi = [
            (0, 762, 718, 0, 1, 1, "gimi_coder", 1),
            (16, 762, 715, 0, 1, 1, "gimi_coder", 1),
            (32, 762, 718, 0, 1, 1, "gimi_coder", 1),
            (53.8, 762, 714, 0, 1, 1, "gimi_coder", 1),
            (54, 762, 718, 0, -1, 1, "gimi_aha", 1),
            (66, 762, 713, -1.5, -1, 1, "gimi_aha", 1),
            (85.8, 762, 718, 0, -1, 1, "gimi_aha", 1),
            (86, 762, 718, 0, 1, 1, "gimi_coder", 1),
            (100, 762, 718, 0, 1, 1, "gimi_coder", 1),
        ]
        actors.append(("g", gimi, sw, sh, "gAuraCyan"))
        fxs.append(("fx", "c1", "gCodeCard", [
            (0, 682, 616, -4, 0.9, 0.9, 0.92),
            (26, 678, 606, -2, 0.94, 0.94, 0.96),
            (52, 682, 616, -4, 0.9, 0.9, 0.9),
            (72, 676, 608, 0, 0.96, 0.96, 0.98),
            (100, 682, 616, -4, 0.9, 0.9, 0.92),
        ]))
        fxs.append(("fx", "c2", "gCodeCard", [
            (0, 822, 594, 5, 0.72, 0.72, 0.8),
            (30, 826, 584, 3, 0.76, 0.76, 0.88),
            (60, 822, 594, 5, 0.72, 0.72, 0.84),
            (100, 822, 594, 5, 0.72, 0.72, 0.8),
        ]))
        fxs.append(("fx", "bulb", "gBulb", [
            (0, 804, round(718 - sh * 0.9, 1), 0, 0.2, 0.2, 0),
            (52, 804, round(718 - sh * 0.9, 1), 0, 0.2, 0.2, 0),
            (56, 804, round(718 - sh * 0.96, 1), 0, 1.15, 1.15, 1),
            (76, 804, round(718 - sh * 0.98, 1), 6, 1.0, 1.0, 0.98),
            (84, 804, round(718 - sh * 0.9, 1), 0, 0.3, 0.3, 0),
            (100, 804, round(718 - sh * 0.9, 1), 0, 0.2, 0.2, 0),
        ]))
        fxs.append(("fx", "sp1", "gSpark", [
            (0, 728, 650, 0, 0.2, 0.2, 0),
            (18, 722, 626, 18, 0.65, 0.65, 0.9),
            (34, 718, 608, 36, 0.2, 0.2, 0),
            (100, 718, 608, 0, 0.2, 0.2, 0),
        ]))

    elif mode == "roamer":
        gimi = [
            (0, 762, 704, 0, 1, 1, "gimi_glide", 1),
            (12, 756, 694, -3, 1, 1, "gimi_glide", 1),
            (30, 434, 678, -6, 1, 1, "gimi_glide", 1),
            (33, 432, 696, 0, 0.72, 0.72, "gimi_peek", 1),
            (42, 432, 692, 0, 0.72, 0.72, "gimi_peek", 1),
            (51, 432, 696, 0, 0.72, 0.72, "gimi_peek", 1),
            (54, 424, 678, -6, 1, 1, "gimi_glide", 1),
            (66, 114, 694, -3, 1, 1, "gimi_glide", 1),
            (68, 112, 696, 0, 0.88, 0.88, "gimi_shush", 1),
            (80, 112, 692, -2, 0.88, 0.88, "gimi_shush", 1),
            (82.8, 116, 682, 0, 0.88, 0.88, "gimi_shush", 1),
            (83, 116, 682, 4, -1, 1, "gimi_glide", 1),
            (99.7, 762, 704, 0, -1, 1, "gimi_glide", 1),
            (99.9, 762, 704, 0, 1, 1, "gimi_glide", 1),
            (100, 762, 704, 0, 1, 1, "gimi_glide", 1),
        ]
        actors.append(("g", gimi, sw, sh, "gAuraCyan"))
        fxs.append(("fx", "shh", "gSpark", [
            (0, 62, 624, 0, 0.2, 0.2, 0),
            (67, 62, 624, 0, 0.2, 0.2, 0),
            (72, 46, 616, 16, 1.15, 1.15, 0.95),
            (80, 32, 608, 32, 0.5, 0.5, 0),
            (100, 32, 608, 0, 0.2, 0.2, 0),
        ]))
        fxs.append(("fx", "trl", "gSpark", [
            (0, 720, 650, 0, 0.2, 0.2, 0),
            (18, 620, 636, 14, 0.85, 0.85, 0.9),
            (30, 480, 630, 28, 0.3, 0.3, 0),
            (58, 320, 634, 18, 0.85, 0.85, 0.9),
            (68, 170, 640, 32, 0.2, 0.2, 0),
            (100, 170, 640, 0, 0.2, 0.2, 0),
        ]))
        q_x, q_y = 758.0, round(704.0 - sh, 1)

    elif mode == "familiars":
        gimi = [
            (0, 772, 718, 0, 1, 1, "gimi_tablet", 1),
            (69.8, 772, 715, 0, 1, 1, "gimi_tablet", 1),
            (70, 772, 718, 0, -1, 1, "gimi_aha", 1),
            (84, 772, 712, -1.5, -1, 1, "gimi_aha", 1),
            (91.8, 772, 718, 0, -1, 1, "gimi_aha", 1),
            (92, 772, 718, 0, 1, 1, "gimi_tablet", 1),
            (100, 772, 718, 0, 1, 1, "gimi_tablet", 1),
        ]
        ch_a = [
            (0, 170, 686, 0, -1, 1, "chibi_chase", 1),
            (18, 420, 682, -6, -1, 1, "chibi_chase", 1),
            (18.2, 420, 682, -6, 1, 1, "chibi_chase", 1),
            (34, 290, 684, 6, 1, 1, "chibi_chase", 1),
            (41, 318, 676, 0, 1, 1, "chibi_chase", 1),
            (46, 318, 676, 0, 0.3, 0.3, "chibi_chase", 0),
            (72, 660, 666, 0, 0.3, 0.3, "chibi_chase", 0),
            (76, 650, 658, -6, -1, 1, "chibi_chase", 1),
            (88, 646, 644, 6, -1, 1, "chibi_chase", 1),
            (95, 170, 686, 0, -1, 1, "chibi_chase", 1),
            (100, 170, 686, 0, -1, 1, "chibi_chase", 1),
        ]
        ch_b = [
            (0, 318, 676, 0, 0.3, 0.3, "chibi_check", 0),
            (41, 318, 676, 0, 0.3, 0.3, "chibi_check", 0),
            (45, 326, 664, -4, 1, 1, "chibi_check", 1),
            (68, 702, 646, 2, 1, 1, "chibi_check", 1),
            (82, 694, 636, -6, 1, 1, "chibi_check", 1),
            (92, 694, 646, 0, 0.3, 0.3, "chibi_check", 0),
            (100, 318, 676, 0, 0.3, 0.3, "chibi_check", 0),
        ]
        actors.append(("g", gimi, sw, sh, "gAuraCyan"))
        actors.append(("ca", ch_a, cw, ch, None))
        actors.append(("cb", ch_b, cw, ch, None))
        fxs.append(("fx", "bug", "gBug", [
            (0, 232, 672, 0, 1, 1, 1),
            (18, 494, 668, 0, 1, 1, 1),
            (22, 494, 668, 0, -1, 1, 1),
            (38, 322, 668, 0, -1, 1, 1),
            (41, 318, 668, 0, -1.2, 0.7, 1),
            (43, 318, 668, 0, 0.2, 0.2, 0),
            (95, 232, 672, 0, 1, 1, 0),
            (100, 232, 672, 0, 1, 1, 1),
        ]))
        fxs.append(("fx", "zap", "gSpark", [
            (0, 318, 664, 0, 0.2, 0.2, 0),
            (40, 318, 664, 0, 0.2, 0.2, 0),
            (43, 318, 664, 20, 1.5, 1.5, 1),
            (49, 318, 664, 42, 0.4, 0.4, 0),
            (100, 318, 664, 0, 0.2, 0.2, 0),
        ]))
        fxs.append(("fx", "chk", "gCheckRing", [
            (0, 720, 626, 0, 0.2, 0.2, 0),
            (67, 720, 626, 0, 0.2, 0.2, 0),
            (71, 720, 626, 0, 1.15, 1.15, 1),
            (86, 720, 620, 0, 1.0, 1.0, 0.9),
            (92, 720, 620, 0, 0.3, 0.3, 0),
            (100, 720, 620, 0, 0.2, 0.2, 0),
        ]))
        q_x = 768.0

    else:
        gimi = [
            (0, 776, 718, 0, 1, 1, "gimi_tablet", 1),
            (24, 776, 716, 0, 1, 1, "gimi_tablet", 1),
            (28, 766, 718, 0, 1, 1, "gimi_ribbon", 1),
            (71.8, 766, 714, 0, 1, 1, "gimi_ribbon", 1),
            (72, 776, 718, 0, -1, 1, "gimi_aha", 1),
            (86, 776, 714, -1.5, -1, 1, "gimi_aha", 1),
            (91.8, 776, 718, 0, -1, 1, "gimi_aha", 1),
            (92, 776, 718, 0, 1, 1, "gimi_tablet", 1),
            (100, 776, 718, 0, 1, 1, "gimi_tablet", 1),
        ]
        actors.append(("g", gimi, sw * 1.38, sh, "gAuraCyan"))
        ribbon = (
            "M684 616 C590 590 486 654 366 616 C244 578 138 634 46 604",
            [(0, 920, 0), (27, 920, 0), (38, 0, 1), (64, 0, 1), (72, 920, 0), (100, 920, 0)],
        )
        fxs.append(("fx", "orb", "gSpark", [
            (0, 44, 608, 0, 0.2, 0.2, 0),
            (37, 44, 608, 0, 0.2, 0.2, 0),
            (42, 44, 608, 12, 1.45, 1.45, 1),
            (62, 44, 608, 36, 1.25, 1.25, 0.9),
            (70, 44, 608, 52, 0.3, 0.3, 0),
            (100, 44, 608, 0, 0.2, 0.2, 0),
        ]))
        q_x = 766.0

    return actors, fxs, ribbon, q_x, q_y


def build_gimi_scene(mode, sz_cfg, gimi_meta, gimi_b64):
    actors, fxs, ribbon, q_x, q_y = _gimi_spec(mode, sz_cfg)
    css_parts = []
    svg_parts = []

    if ribbon is not None:
        d_path, rframes = ribbon
        stops = "".join(f"{_fn(p)}%{{stroke-dashoffset:{_fn(off)};opacity:{_fn(op)}}}" for p, off, op in rframes)
        css_parts.append(f".g-rib{{animation:gk-rib var(--gcycle,9s) linear infinite}}@keyframes gk-rib{{{stops}}}")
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


def render_gimi_snapshot_svg(mode, t_frac, sz_cfg, gimi_meta, gimi_b64):
    pct = (t_frac % 1.0) * 100.0
    actors, fxs, ribbon, _, _ = _gimi_spec(mode, sz_cfg)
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
        href = f"data:image/webp;base64,{gimi_b64[pk]}"
        aura = f'<ellipse cx="0" cy="{round(-mh * 0.48, 1)}" rx="{round(mw * 0.58, 1)}" ry="{round(mh * 0.5, 1)}" fill="url(#{aura_id})"/>' if aura_id else ""
        parts.append(
            f'<g opacity="{_fn(op)}" transform="translate({_fn(x)},{_fn(y)}) rotate({_fn(r)}) scale({_fn(sx)},{_fn(sy)})">'
            f'{aura}<image x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" width="{dw}" height="{dh}" href="{href}"/></g>'
        )
    return "".join(parts)
