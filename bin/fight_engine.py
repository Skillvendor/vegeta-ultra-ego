import math


def _fit_dim(wh, max_w, max_h):
    w, h = wh
    sc = min(max_w / max(w, 1), max_h / max(h, 1))
    return round(w * sc, 1), round(h * sc, 1)


def _fmt_num(v):
    r = round(float(v), 2)
    if r == int(r):
        return str(int(r))
    return str(r)


def _normalize_waypoints(waypoints):
    wps = sorted(waypoints, key=lambda w: w[0])
    if wps[0][0] > 0:
        first = wps[0]
        wps.insert(0, (0,) + first[1:])
    if wps[-1][0] < 100:
        last = wps[-1]
        wps.append((100,) + last[1:])
    return wps


def _actor_motion_css(prefix, waypoints):
    wps = _normalize_waypoints(waypoints)
    stops = []
    for pct, x, y, rot, sx, sy, _, op in wps:
        stops.append(
            f"{_fmt_num(pct)}%{{"
            f"transform:translate({_fmt_num(x)}px,{_fmt_num(y)}px) rotate({_fmt_num(rot)}deg) scale({_fmt_num(sx)},{_fmt_num(sy)});"
            f"opacity:{_fmt_num(op)}}}"
        )
    kf = f"@keyframes kf-{prefix}{{{''.join(stops)}}}"
    cls = f".act-{prefix}{{animation:kf-{prefix} var(--cycle,5.2s) linear infinite}}"
    return cls + kf


def _actor_pose_css(prefix, waypoints):
    wps = _normalize_waypoints(waypoints)
    poses = []
    for wp in wps:
        pk = wp[6]
        if pk not in poses:
            poses.append(pk)
    spans = {pk: [] for pk in poses}
    for idx in range(len(wps) - 1):
        t0 = wps[idx][0]
        t1 = wps[idx + 1][0]
        pk = wps[idx][6]
        if t1 > t0:
            if spans[pk] and abs(spans[pk][-1][1] - t0) < 1e-6:
                spans[pk][-1] = (spans[pk][-1][0], t1)
            else:
                spans[pk].append((t0, t1))
    css_parts = []
    pose_map = {}
    for p_idx, pk in enumerate(poses):
        pose_map[pk] = p_idx
        if len(poses) == 1:
            continue
        events = []
        active_at_0 = any(a <= 0 < b for a, b in spans[pk])
        events.append((0.0, 1 if active_at_0 else 0))
        for a, b in spans[pk]:
            if a > 0:
                events.append((a, 1))
            if b < 100:
                events.append((b, 0))
        dedup = {}
        for t, val in events:
            dedup[round(t, 3)] = val
        ordered = sorted(dedup.items(), key=lambda it: it[0])
        stops = "".join(f"{_fmt_num(t)}%{{opacity:{val}}}" for t, val in ordered)
        stops += f"100%{{opacity:{1 if active_at_0 else 0}}}"
        cname = f"p-{prefix}-{p_idx}"
        css_parts.append(f".{cname}{{animation:kf-{cname} var(--cycle,5.2s) step-end infinite}}")
        css_parts.append(f"@keyframes kf-{cname}{{{stops}}}")
    return "".join(css_parts), poses, pose_map


def _fx_css(prefix, frames):
    fs = sorted(frames, key=lambda f: f[0])
    if fs[0][0] > 0:
        f0 = fs[0]
        fs.insert(0, (0,) + f0[1:])
    if fs[-1][0] < 100:
        fl = fs[-1]
        fs.append((100,) + fl[1:])
    stops = []
    for pct, x, y, rot, sx, sy, op in fs:
        stops.append(
            f"{_fmt_num(pct)}%{{"
            f"transform:translate({_fmt_num(x)}px,{_fmt_num(y)}px) rotate({_fmt_num(rot)}deg) scale({_fmt_num(sx)},{_fmt_num(sy)});"
            f"opacity:{_fmt_num(op)}}}"
        )
    kf = f"@keyframes kf-fx-{prefix}{{{''.join(stops)}}}"
    cls = f".fx-{prefix}{{animation:kf-fx-{prefix} var(--cycle,5.2s) linear infinite}}"
    return cls + kf


def _beam_fx(prefix, x1, y1, x2, y2, width, grad_id, core_color, t_start, t_peak, t_hold, t_end, pulse_y=1.0):
    dx = x2 - x1
    dy = y2 - y1
    dist = max(4.0, math.hypot(dx, dy))
    ang = math.degrees(math.atan2(dy, dx))
    frames = [
        (0, x1, y1, ang, 0.0, 0.6, 0),
        (t_start, x1, y1, ang, 0.02, 0.7, 0),
        (t_start + 1, x1, y1, ang, 0.18, 1.0, 1),
        (t_peak, x1, y1, ang, 1.0, pulse_y, 1),
        (t_hold, x1, y1, ang, 1.0, round(pulse_y * 0.9, 2), 0.95),
        (t_end, x1, y1, ang, 1.0, 0.15, 0),
        (100, x1, y1, ang, 0.0, 0.15, 0),
    ]
    half = round(width * 0.5, 1)
    chalf = round(width * 0.2, 1)
    cw = round(width * 0.4, 1)
    d = round(dist, 1)
    svg = (
        f'<g class="fx-{prefix}" opacity="0">'
        f'<rect x="0" y="{-half}" width="{d}" height="{round(width, 1)}" rx="{half}" fill="url(#{grad_id})"/>'
        f'<rect x="0" y="{-chalf}" width="{d}" height="{cw}" rx="{chalf}" fill="{core_color}" fill-opacity="0.88"/>'
        "</g>"
    )
    return _fx_css(prefix, frames), svg, frames


def _proj_fx(prefix, href, x1, y1, x2, y2, t_start, t_end, scale=1.0, spin=0.0):
    dx = x2 - x1
    dy = y2 - y1
    ang = math.degrees(math.atan2(dy, dx))
    frames = [
        (0, x1, y1, ang, 0.2 * scale, 0.2 * scale, 0),
        (t_start, x1, y1, ang, 0.45 * scale, 0.45 * scale, 0),
        (min(t_end - 1, t_start + 1.5), x1 + dx * 0.1, y1 + dy * 0.1, ang + spin * 0.1, scale, scale, 1),
        (t_end - 0.5, x2, y2, ang + spin, scale * 1.08, scale * 1.08, 1),
        (t_end + 1, x2, y2, ang + spin, scale * 1.35, scale * 1.35, 0),
        (100, x2, y2, ang + spin, 0.2 * scale, 0.2 * scale, 0),
    ]
    svg = f'<g class="fx-{prefix}" opacity="0"><use href="#{href}"/></g>'
    return _fx_css(prefix, frames), svg, frames


def _burst_fx(prefix, href, x, y, t_hit, dur=9.0, s_max=1.35, rot=0.0):
    t_pre = max(0.0, t_hit - 1.0)
    t_mid = min(99.0, t_hit + dur * 0.42)
    t_end = min(99.5, t_hit + dur)
    frames = [
        (0, x, y, rot, 0.2, 0.2, 0),
        (t_pre, x, y, rot, 0.2, 0.2, 0),
        (t_hit, x, y, rot, s_max * 0.9, s_max * 0.9, 1),
        (t_mid, x, y, rot + 14.0, s_max * 1.25, s_max * 1.25, 0.9),
        (t_end, x, y, rot + 28.0, s_max * 1.55, s_max * 1.55, 0),
        (100, x, y, rot + 28.0, 0.2, 0.2, 0),
    ]
    svg = f'<g class="fx-{prefix}" opacity="0"><use href="#{href}"/></g>'
    return _fx_css(prefix, frames), svg, frames


def _flash_rect_fx(prefix, color, t_hit, peak_op=0.28, width=260, height=760):
    t_pre = max(0.0, t_hit - 1.0)
    t_end = min(99.5, t_hit + 4.0)
    stops = (
        f"0%,{_fmt_num(t_pre)}%,{_fmt_num(t_end)}%,100%{{opacity:0}}"
        f"{_fmt_num(t_hit)}%{{opacity:{_fmt_num(peak_op)}}}"
    )
    css = f".fx-{prefix}{{animation:kf-fx-{prefix} var(--cycle,5.2s) linear infinite}}@keyframes kf-fx-{prefix}{{{stops}}}"
    svg = f'<rect class="fx-{prefix}" x="0" y="0" width="{width}" height="{height}" fill="{color}" opacity="0"/>'
    frames = [(0, 0, 0, 0, 1, 1, 0), (t_pre, 0, 0, 0, 1, 1, 0), (t_hit, 0, 0, 0, 1, 1, peak_op), (t_end, 0, 0, 0, 1, 1, 0), (100, 0, 0, 0, 1, 1, 0)]
    return css, svg, frames, ("rect", color)


def _ring_fx(prefix, x, y, r, stroke, t_hit, dur=10.0, s_end=2.4):
    t_pre = max(0.0, t_hit - 0.8)
    t_mid = min(99.0, t_hit + dur * 0.45)
    t_end = min(99.5, t_hit + dur)
    frames = [
        (0, x, y, 0, 0.25, 0.25, 0),
        (t_pre, x, y, 0, 0.25, 0.25, 0),
        (t_hit, x, y, 0, 0.55, 0.55, 0.95),
        (t_mid, x, y, 0, s_end * 0.72, s_end * 0.72, 0.65),
        (t_end, x, y, 0, s_end, s_end, 0),
        (100, x, y, 0, 0.25, 0.25, 0),
    ]
    svg = f'<g class="fx-{prefix}" opacity="0"><circle r="{r}" fill="none" stroke="{stroke}" stroke-width="2.6"/></g>'
    return _fx_css(prefix, frames), svg, frames


def _bubble_fx(prefix, radius, cy, frames):
    rx = round(radius * 0.22, 1)
    ry = round(radius * 0.12, 1)
    hx = round(-radius * 0.34, 1)
    hy = round(cy - radius * 0.34, 1)
    stops = []
    for pct, sx, sy, op in frames:
        stops.append(f"{_fmt_num(pct)}%{{transform:scale({_fmt_num(sx)},{_fmt_num(sy)});opacity:{_fmt_num(op)}}}")
    css = f".fx-{prefix}{{animation:kf-fx-{prefix} var(--cycle,5.2s) linear infinite;transform-origin:0px {cy}px}}@keyframes kf-fx-{prefix}{{{''.join(stops)}}}"
    init_op = frames[0][3]
    svg = (
        f'<g class="fx-{prefix}" opacity="{_fmt_num(init_op)}">'
        f'<circle cx="0" cy="{cy}" r="{radius}" fill="url(#bubFill)" stroke="#e9d5ff" stroke-width="2" stroke-opacity="0.9"/>'
        f'<ellipse cx="{hx}" cy="{hy}" rx="{rx}" ry="{ry}" fill="#ffffff" fill-opacity="0.52" transform="rotate(-25)"/>'
        "</g>"
    )
    return css, svg, frames


def _aura_markup(aura_prefix, scale_val=0.92, cy=-6.0):
    if not aura_prefix:
        return ""
    s = round(scale_val, 2)
    return (
        f'<g opacity="0.72" transform="translate(0,{cy}) scale({s})">'
        f'<use class="af af1" href="#{aura_prefix}1"/>'
        f'<use class="af af2" opacity="0" href="#{aura_prefix}2"/>'
        f'<use class="af af3" opacity="0" href="#{aura_prefix}3"/>'
        "</g>"
    )


def _ch(y, bs):
    return round(y - 44.0 * bs, 1)


def _scene_spec(fight_mode, bs):
    actors = []
    fxs = []
    static_fx = []
    bubbles = {}

    if fight_mode == "brawl_3way":
        veg = [
            (0, 68, 466, 0, 1, 1, "hero_vegeta", 1),
            (10, 68, 466, -4, 1, 1, "vegeta_dash", 1),
            (16, 122, 452, 8, 1, 1, "veg_f2", 1),
            (19, 126, 452, 6, 1, 1, "veg_f2", 1),
            (25, 106, 458, -4, 1, 1, "hero_vegeta", 1),
            (31, 86, 466, -10, 1, 1, "vegeta_recoil", 1),
            (39, 58, 594, -14, 1, 1, "vegeta_recoil", 1),
            (48, 58, 594, 0, 1, 1, "hero_vegeta", 1),
            (58, 58, 594, -2, 1, 1, "vegeta_beam", 1),
            (69, 58, 594, 0, 1, 1, "vegeta_beam", 1),
            (74, 58, 594, 0, 1, 1, "hero_vegeta", 1),
            (78.5, 58, 594, 0, 1, 1, "hero_vegeta", 1),
            (79.5, 58, 594, 0, 0.3, 1.4, "vegeta_dash", 0),
            (81.5, 152, 322, 0, -0.3, 1.4, "veg_f3", 0),
            (82.5, 152, 322, -6, -1, 1, "veg_f3", 1),
            (87, 132, 344, 6, -1, 1, "veg_f3", 1),
            (94, 68, 466, 0, 1, 1, "hero_vegeta", 1),
            (100, 68, 466, 0, 1, 1, "hero_vegeta", 1),
        ]
        ill = [
            (0, 192, 456, 0, -1, 1, "hero_illidan", 1),
            (15, 192, 456, 0, -1, 1, "hero_illidan", 1),
            (18, 196, 452, 6, -1, 1, "illidan_recoil", 1),
            (24, 214, 444, 10, -1, 1, "illidan_recoil", 1),
            (27, 198, 448, -8, -1, 1, "ill_f3", 1),
            (32, 152, 458, 12, -1, 1, "ill_f3", 1),
            (40, 158, 446, 0, -1, 1, "ill_f1", 1),
            (47, 158, 452, -6, -1, 1, "illidan_recoil", 1),
            (54, 162, 456, 8, -1, 1, "illidan_recoil", 1),
            (63, 162, 456, 0, -1, 1, "illidan_recoil", 1),
            (70, 206, 324, 14, -1, 1, "illidan_recoil", 1),
            (75, 202, 328, 0, -1, 1, "illidan_eyebeam", 1),
            (84, 202, 328, 0, -1, 1, "illidan_eyebeam", 1),
            (86, 198, 336, 12, -1, 1, "illidan_recoil", 1),
            (93, 192, 456, 0, -1, 1, "hero_illidan", 1),
            (100, 192, 456, 0, -1, 1, "hero_illidan", 1),
        ]
        sang = [
            (0, 130, 184, 0, 1, 1, "sanguinius_guard", 1),
            (38, 130, 184, -4, 1, 1, "sang_f1", 1),
            (43, 132, 232, 8, 1, 1, "sanguinius_dive", 1),
            (48, 134, 366, 14, 1, 1, "sang_f3", 1),
            (54, 130, 362, 6, 1, 1, "sang_f2", 1),
            (62, 126, 370, 0, 1, 1, "sang_f2", 1),
            (70, 74, 196, -12, 1, 1, "sanguinius_guard", 1),
            (90, 124, 186, 0, 1, 1, "sanguinius_guard", 1),
            (100, 130, 184, 0, 1, 1, "sanguinius_guard", 1),
        ]
        actors = [
            ("v", veg, 92 * bs, 104 * bs, "auP"),
            ("i", ill, 98 * bs, 102 * bs, "auG"),
            ("s", sang, 94 * bs, 108 * bs, "auY"),
        ]
        fxs.append(("burst", "cl1", "bClash", 168, _ch(448, bs), 18, 9, 1.15, 0))
        fxs.append(("burst", "cl2", "bSlashArc", 122, _ch(456, bs), 31, 9, 1.25, -18))
        fxs.append(("burst", "cl3", "bMiniBoom", 118, _ch(458, bs), 32, 8, 1.35, 10))
        fxs.append(("burst", "cl4", "bClash", 146, _ch(414, bs), 48, 10, 1.25, 16))
        fxs.append(("beam", "bm1", 82, _ch(586, bs), 148, _ch(416, bs), 24, "beamRightP", "#f5d0fe", 60, 63, 70, 73, 1.15))
        fxs.append(("burst", "cl5", "bClash", 148, _ch(416, bs), 63, 12, 1.45, 22))
        fxs.append(("beam", "bm2", 184, _ch(316, bs), 58, _ch(568, bs), 22, "beamRightG", "#d1fae5", 76, 80, 84, 86, 1.1))
        fxs.append(("burst", "zf1", "bZFlash", 58, _ch(576, bs), 79, 5, 1.1, 0))
        fxs.append(("burst", "zf2", "bZFlash", 152, _ch(322, bs), 81.5, 5, 1.1, 0))
        fxs.append(("burst", "cl6", "bMiniBoom", 180, _ch(332, bs), 86, 8, 1.25, -12))
        fxs.append(("flash", "fls", "#ffffff", 63, 0.24))

    elif fight_mode == "aerial_duel":
        veg = [
            (0, 130, 684, 0, 1, 1, "vegeta_beam", 1),
            (20, 128, 676, -2, 1, 1, "vegeta_beam", 1),
            (38, 132, 688, 2, 1, 1, "vegeta_beam", 1),
            (58, 130, 684, 0, 1, 1, "vegeta_beam", 1),
            (63, 126, 704, -10, 1, 1, "vegeta_recoil", 1),
            (78, 130, 686, 0, 1, 1, "vegeta_beam", 1),
            (100, 130, 684, 0, 1, 1, "vegeta_beam", 1),
        ]
        ill = [
            (0, 130, 184, 0, 1, 1, "illidan_eyebeam", 1),
            (20, 132, 174, 2, 1, 1, "illidan_eyebeam", 1),
            (38, 128, 194, -2, 1, 1, "illidan_eyebeam", 1),
            (58, 130, 184, 0, 1, 1, "illidan_eyebeam", 1),
            (63, 134, 156, 10, 1, 1, "illidan_recoil", 1),
            (78, 130, 182, 0, 1, 1, "illidan_eyebeam", 1),
            (100, 130, 184, 0, 1, 1, "illidan_eyebeam", 1),
        ]
        sang = [
            (0, 52, 344, 0, 1, 1, "sanguinius_guard", 1),
            (44, 52, 344, -6, 1, 1, "sang_f1", 1),
            (55, 92, 386, 10, 1, 1, "sanguinius_dive", 1),
            (61, 134, 412, 16, 1, 1, "sang_f2", 1),
            (69, 206, 442, 6, 1, 1, "sang_f4", 1),
            (84, 140, 290, -4, -1, 1, "sanguinius_guard", 1),
            (100, 52, 344, 0, 1, 1, "sanguinius_guard", 1),
        ]
        actors = [
            ("i", ill, 106 * bs, 106 * bs, "auG"),
            ("v", veg, 98 * bs, 108 * bs, "auP"),
            ("s", sang, 90 * bs, 104 * bs, "auY"),
        ]
        fxs.append(("beam", "bup", 130, 622, 130, 392, 26, "beamRightP", "#f5d0fe", 0, 18, 59, 63, 1.18))
        fxs.append(("beam", "bdn", 130, 152, 130, 392, 26, "beamRightG", "#d1fae5", 0, 18, 59, 63, 1.18))
        fxs.append(("beam", "bup2", 130, 622, 130, 392, 24, "beamRightP", "#f5d0fe", 76, 82, 97, 99.5, 1.12))
        fxs.append(("beam", "bdn2", 130, 152, 130, 392, 24, "beamRightG", "#d1fae5", 76, 82, 97, 99.5, 1.12))
        fxs.append(("custom_move", "core", "bClash", [
            (0, 130, 392, 0, 1.1, 1.1, 1),
            (20, 130, 314, 18, 1.28, 1.28, 1),
            (38, 130, 470, -18, 1.25, 1.25, 1),
            (58, 130, 392, 12, 1.2, 1.2, 1),
            (61, 130, 392, 36, 1.9, 1.9, 1),
            (68, 130, 392, 60, 2.3, 2.3, 0),
            (78, 130, 392, 0, 0.9, 0.9, 0.95),
            (100, 130, 392, 0, 1.1, 1.1, 1),
        ]))
        fxs.append(("burst", "slice", "bSlashGold", 132, 394, 60, 10, 1.6, -12))
        fxs.append(("flash", "fls", "#fef08a", 61, 0.25))

    elif fight_mode == "veg_vs_ill":
        veg = [
            (0, 62, 596, 0, 1, 1, "hero_vegeta", 1),
            (10, 62, 596, -2, 1, 1, "veg_f4", 1),
            (20, 62, 596, 0, 1, 1, "hero_vegeta", 1),
            (30, 62, 596, -3, 1, 1, "veg_f4", 1),
            (42, 62, 596, 0, 1, 1, "hero_vegeta", 1),
            (50, 62, 596, -3, 1, 1, "veg_f4", 1),
            (68, 62, 596, 0, 1, 1, "hero_vegeta", 1),
            (80, 62, 596, -8, 1, 1, "vegeta_recoil", 1),
            (92, 62, 596, 0, 1, 1, "hero_vegeta", 1),
            (100, 62, 596, 0, 1, 1, "hero_vegeta", 1),
        ]
        ill = [
            (0, 196, 434, 0, -1, 1, "hero_illidan", 1),
            (18, 196, 434, 0, -1, 1, "hero_illidan", 1),
            (23, 192, 434, -8, -1, 1, "ill_f2", 1),
            (34, 196, 424, 0, -1, 1, "hero_illidan", 1),
            (40, 194, 344, 16, -1, 1, "ill_f3", 1),
            (52, 196, 444, 0, -1, 1, "hero_illidan", 1),
            (57, 194, 442, -6, -1, 1, "ill_f4", 1),
            (68, 196, 444, 0, -1, 1, "ill_f1", 1),
            (74, 194, 442, 8, -1, 1, "ill_f2", 1),
            (88, 196, 434, 0, -1, 1, "hero_illidan", 1),
            (100, 196, 434, 0, -1, 1, "hero_illidan", 1),
        ]
        sang = [
            (0, 114, 178, 0, 1, 1, "sanguinius_guard", 1),
            (64, 114, 178, -6, 1, 1, "sanguinius_guard", 1),
            (68, 114, 176, 10, 1, 1, "sang_f4", 1),
            (78, 114, 178, 0, 1, 1, "sanguinius_guard", 1),
            (100, 114, 178, 0, 1, 1, "sanguinius_guard", 1),
        ]
        actors = [
            ("s", sang, 88 * bs, 102 * bs, "auY"),
            ("v", veg, 92 * bs, 104 * bs, "auP"),
            ("i", ill, 98 * bs, 102 * bs, "auG"),
        ]
        fxs.append(("proj", "b1", "bHakai", 84, _ch(586, bs), 178, _ch(434, bs), 11, 23, 1.0, 0))
        fxs.append(("burst", "e1", "bMiniBoom", 178, _ch(434, bs), 23, 8, 1.25, 0))
        fxs.append(("proj", "b2", "bHakai", 84, _ch(586, bs), 252, _ch(414, bs), 31, 46, 1.0, 0))
        fxs.append(("burst", "e2", "bMiniBoom", 244, _ch(414, bs), 46, 7, 1.0, 15))
        fxs.append(("proj", "b3", "bHakai", 84, _ch(586, bs), 182, _ch(442, bs), 50, 57.5, 1.05, 0))
        fxs.append(("proj", "b3r", "bHakai", 182, _ch(442, bs), 114, _ch(178, bs), 58, 67.5, 1.1, 0))
        fxs.append(("burst", "e3", "bClash", 114, _ch(178, bs), 67.5, 9, 1.05, 0))
        fxs.append(("proj", "fc", "bFel", 182, _ch(442, bs), 76, _ch(596, bs), 73, 81, 1.15, 0))
        fxs.append(("burst", "e4", "bMiniBoom", 76, _ch(596, bs), 81, 9, 1.3, -12))

    elif fight_mode == "hakai_pillar":
        sang = [
            (0, 130, 156, 0, 1, 1, "sanguinius_guard", 1),
            (18, 130, 114, -4, 1, 1, "sang_f1", 1),
            (32, 130, 316, 10, 1, 1, "sanguinius_dive", 1),
            (38, 130, 512, 12, 1, 1, "sang_f3", 1),
            (46, 130, 502, -6, 1, 1, "sang_f4", 1),
            (58, 130, 186, -8, 1, 1, "sanguinius_guard", 1),
            (100, 130, 156, 0, 1, 1, "sanguinius_guard", 1),
        ]
        veg = [
            (0, 130, 676, 0, 1, 1, "hero_vegeta", 1),
            (34, 130, 676, 0, 1, 1, "vegeta_recoil", 1),
            (43, 130, 676, -2, 1, 1, "vegeta_beam", 1),
            (58, 130, 676, 0, 1, 1, "vegeta_beam", 1),
            (74, 130, 676, 0, 1, 1, "hero_vegeta", 1),
            (100, 130, 676, 0, 1, 1, "hero_vegeta", 1),
        ]
        ill = [
            (0, 202, 434, 0, -1, 1, "hero_illidan", 1),
            (42, 202, 434, 0, -1, 1, "hero_illidan", 1),
            (48, 224, 344, 18, -1, 1, "illidan_recoil", 1),
            (62, 212, 322, -12, -1, 1, "ill_f3", 1),
            (84, 202, 434, 0, -1, 1, "hero_illidan", 1),
            (100, 202, 434, 0, -1, 1, "hero_illidan", 1),
        ]
        actors = [
            ("s", sang, 96 * bs, 110 * bs, "auY"),
            ("i", ill, 94 * bs, 100 * bs, "auG"),
            ("v", veg, 94 * bs, 106 * bs, "auP"),
        ]
        fxs.append(("custom_move", "cmt", "bGold", [
            (0, 130, 120, 90, 0.2, 0.2, 0),
            (20, 130, 120, 90, 1.0, 1.4, 0.9),
            (38, 130, 492, 90, 1.6, 2.2, 1),
            (42, 130, 502, 90, 2.0, 0.4, 0),
            (100, 130, 120, 90, 0.2, 0.2, 0),
        ]))
        fxs.append(("ring", "dm", 130, _ch(616, bs), 74, "#e9d5ff", 44, 18, 2.4))
        fxs.append(("burst", "cl", "bClash", 130, _ch(554, bs), 38, 12, 1.5, 0))
        fxs.append(("flash", "fls", "#f5d0fe", 44, 0.28))

    elif fight_mode == "bubble_timeout":
        sang = [
            (0, 130, 174, 0, 1, 1, "sanguinius_guard", 1),
            (50, 144, 158, 3, 1, 1, "sanguinius_guard", 1),
            (100, 130, 174, 0, 1, 1, "sanguinius_guard", 1),
        ]
        veg = [
            (0, 74, 542, -6, 1, 1, "vegeta_recoil", 1),
            (12, 82, 524, 4, 1, 1, "veg_f1", 1),
            (22, 86, 514, 6, 1, 1, "veg_f2", 1),
            (32, 64, 560, -12, 1, 1, "vegeta_recoil", 1),
            (44, 72, 540, 0, 1, 1, "vegeta_dash", 1),
            (52, 98, 492, 8, 1, 1, "veg_f2", 1),
            (60, 88, 504, -6, 1, 1, "vegeta_recoil", 1),
            (76, 82, 524, -8, 1, 1, "vegeta_recoil", 1),
            (100, 74, 542, -6, 1, 1, "vegeta_recoil", 1),
        ]
        ill = [
            (0, 186, 434, 6, -1, 1, "illidan_recoil", 1),
            (12, 178, 448, -4, -1, 1, "ill_f2", 1),
            (22, 174, 456, -6, -1, 1, "ill_f4", 1),
            (32, 196, 418, 12, -1, 1, "illidan_recoil", 1),
            (44, 188, 430, 0, -1, 1, "ill_f1", 1),
            (52, 162, 472, -8, -1, 1, "ill_f2", 1),
            (60, 172, 456, 8, -1, 1, "illidan_recoil", 1),
            (76, 180, 440, 10, -1, 1, "illidan_recoil", 1),
            (100, 186, 434, 6, -1, 1, "illidan_recoil", 1),
        ]
        actors = [
            ("s", sang, 90 * bs, 104 * bs, "auY"),
            ("v", veg, 88 * bs, 100 * bs, "auP"),
            ("i", ill, 94 * bs, 100 * bs, "auG"),
        ]
        bubbles["v"] = (round(56 * bs, 1), round(-46 * bs, 1), [
            (0, 1, 1, 1), (21, 1.06, 0.94, 1), (24, 0.9, 1.12, 1),
            (40, 1, 1, 1), (43, 1.45, 1.45, 0), (70, 0.4, 0.4, 0), (73, 1.15, 0.88, 1), (82, 1, 1, 1), (100, 1, 1, 1),
        ])
        bubbles["i"] = (round(60 * bs, 1), round(-46 * bs, 1), [
            (0, 1, 1, 1), (21, 1.06, 0.94, 1), (24, 0.9, 1.12, 1),
            (40, 1, 1, 1), (43, 1.45, 1.45, 0), (70, 0.4, 0.4, 0), (73, 1.15, 0.88, 1), (82, 1, 1, 1), (100, 1, 1, 1),
        ])
        fxs.append(("ring", "bump", 130, _ch(486, bs), 30, "#e9d5ff", 22, 9, 1.8))
        fxs.append(("burst", "cl", "bClash", 130, _ch(476, bs), 52, 8, 1.15, 0))
        fxs.append(("proj", "o1", "bRingP", 268, 560, 86, _ch(520, bs), 62, 72, 1.1, 0))
        fxs.append(("proj", "o2", "bRingG", 268, 520, 178, _ch(440, bs), 64, 72, 1.1, 0))

    elif fight_mode == "barrier_boink":
        sang = [
            (0, 130, 152, 0, 1, 1, "sanguinius_guard", 1),
            (50, 130, 140, 3, 1, 1, "sanguinius_guard", 1),
            (100, 130, 152, 0, 1, 1, "sanguinius_guard", 1),
        ]
        veg = [
            (0, 74, 636, 0, 1, 1, "hero_vegeta", 1),
            (12, 74, 636, -6, 1, 1, "vegeta_dash", 1),
            (25, 116, 536, 10, 1, 1, "veg_f2", 1),
            (28, 114, 540, -14, 0.84, 1.16, "vegeta_recoil", 1),
            (40, 68, 630, -24, 1, 1, "vegeta_recoil", 1),
            (50, 74, 632, 0, 1, 1, "hero_vegeta", 1),
            (58, 74, 632, -4, 1, 1, "vegeta_beam", 1),
            (74, 74, 632, 0, 1, 1, "hero_vegeta", 1),
            (78, 70, 646, -18, 1, 1, "vegeta_recoil", 1),
            (92, 74, 636, 0, 1, 1, "hero_vegeta", 1),
            (100, 74, 636, 0, 1, 1, "hero_vegeta", 1),
        ]
        ill = [
            (0, 194, 274, 0, -1, 1, "hero_illidan", 1),
            (12, 194, 274, 6, -1, 1, "ill_f3", 1),
            (25, 148, 344, -10, -1, 1, "ill_f3", 1),
            (28, 148, 338, 14, -0.84, 1.16, "illidan_recoil", 1),
            (40, 198, 268, 18, -1, 1, "illidan_recoil", 1),
            (54, 194, 274, 0, -1, 1, "hero_illidan", 1),
            (100, 194, 274, 0, -1, 1, "hero_illidan", 1),
        ]
        actors = [
            ("s", sang, 88 * bs, 102 * bs, "auY"),
            ("i", ill, 96 * bs, 100 * bs, "auG"),
            ("v", veg, 90 * bs, 102 * bs, "auP"),
        ]
        static_fx.append(
            '<g transform="translate(130,420)"><use href="#bHexWall"/></g>'
        )
        fxs.append(("burst", "bh1", "bMiniBoom", 122, 444, 26, 8, 1.4, 0))
        fxs.append(("burst", "bh2", "bMiniBoom", 142, 396, 26, 8, 1.4, 18))
        fxs.append(("proj", "vb", "bHakai", 88, _ch(620, bs), 130, 438, 59, 67, 1.1, 0))
        fxs.append(("burst", "wr", "bClash", 130, 438, 67, 8, 1.0, 10))
        fxs.append(("proj", "vbr", "bHakai", 130, 438, 74, _ch(622, bs), 67.5, 76.5, 1.15, 0))
        fxs.append(("burst", "boom", "bClash", 74, _ch(622, bs), 76.5, 10, 1.3, 0))
        fxs.append(("flash", "fls", "#fde68a", 26, 0.22))

    elif fight_mode == "night_spar":
        veg = [
            (0, 62, 622, 0, 1, 1, "hero_vegeta", 1),
            (6, 62, 622, 0, 0.3, 1.4, "veg_f3", 0),
            (10, 146, 360, 0, 0.3, 1.4, "veg_f3", 0),
            (12, 146, 360, 6, 1, 1, "veg_f3", 1),
            (22, 134, 366, -4, 1, 1, "hero_vegeta", 1),
            (72, 106, 560, 0, 1, 1, "hero_vegeta", 1),
            (78, 104, 566, -10, 1, 1, "vegeta_recoil", 1),
            (92, 62, 622, 0, 1, 1, "hero_vegeta", 1),
            (100, 62, 622, 0, 1, 1, "hero_vegeta", 1),
        ]
        ill = [
            (0, 194, 362, 0, -1, 1, "hero_illidan", 1),
            (14, 194, 362, 10, -1, 1, "illidan_recoil", 1),
            (32, 194, 362, 0, -0.3, 1.4, "ill_f4", 0),
            (36, 174, 212, 0, -0.3, 1.4, "ill_f4", 0),
            (38, 174, 212, -8, -1, 1, "ill_f4", 1),
            (54, 186, 224, 10, -1, 1, "illidan_recoil", 1),
            (88, 194, 362, 0, -1, 1, "hero_illidan", 1),
            (100, 194, 362, 0, -1, 1, "hero_illidan", 1),
        ]
        sang = [
            (0, 96, 210, 0, 1, 1, "sanguinius_guard", 1),
            (40, 106, 212, 8, 1, 1, "sanguinius_guard", 1),
            (46, 118, 216, 12, 1, 1, "sang_f2", 1),
            (64, 118, 216, 4, 1, 1, "sang_f1", 1),
            (72, 112, 412, 14, 1, 1, "sang_f3", 1),
            (79, 110, 502, 10, 1, 1, "sang_f3", 1),
            (92, 96, 210, 0, 1, 1, "sanguinius_guard", 1),
            (100, 96, 210, 0, 1, 1, "sanguinius_guard", 1),
        ]
        actors = [
            ("s", sang, 90 * bs, 104 * bs, "auY"),
            ("i", ill, 96 * bs, 100 * bs, "auG"),
            ("v", veg, 90 * bs, 102 * bs, "auP"),
        ]
        fxs.append(("burst", "zf1", "bZFlash", 62, _ch(622, bs), 6, 5, 1.1, 0))
        fxs.append(("burst", "zf2", "bZFlash", 146, _ch(360, bs), 10, 5, 1.1, 0))
        fxs.append(("burst", "c1", "bSlashPurp", 172, _ch(360, bs), 14, 9, 1.35, -14))
        fxs.append(("burst", "zf3", "bZFlash", 174, _ch(212, bs), 36, 5, 1.1, 0))
        fxs.append(("burst", "c2", "bClash", 144, _ch(214, bs), 46, 9, 1.25, 12))
        fxs.append(("burst", "c3", "bSlashGold", 108, _ch(542, bs), 78, 10, 1.4, -18))

    else:
        sang = [
            (0, 130, 316, 0, 1, 1, "sanguinius_guard", 1),
            (22, 130, 300, -4, 1, 1, "sang_f1", 1),
            (32, 130, 294, 4, 1, 1, "sang_f4", 1),
            (66, 130, 316, 0, 1, 1, "sanguinius_guard", 1),
            (100, 130, 316, 0, 1, 1, "sanguinius_guard", 1),
        ]
        veg = [
            (0, 68, 560, 0, 1, 1, "hero_vegeta", 1),
            (22, 68, 550, -6, 1, 1, "veg_f4", 1),
            (36, 68, 556, 0, 1, 1, "vegeta_beam", 1),
            (68, 68, 560, 0, 1, 1, "hero_vegeta", 1),
            (100, 68, 560, 0, 1, 1, "hero_vegeta", 1),
        ]
        ill = [
            (0, 192, 560, 0, -1, 1, "hero_illidan", 1),
            (22, 192, 550, 6, -1, 1, "ill_f4", 1),
            (36, 192, 556, 0, -1, 1, "illidan_eyebeam", 1),
            (68, 192, 560, 0, -1, 1, "hero_illidan", 1),
            (100, 192, 560, 0, -1, 1, "hero_illidan", 1),
        ]
        actors = [
            ("s", sang, 94 * bs, 108 * bs, "auY"),
            ("v", veg, 90 * bs, 102 * bs, "auP"),
            ("i", ill, 94 * bs, 100 * bs, "auG"),
        ]
        fxs.append(("proj", "f1", "bHakai", 68, _ch(540, bs), 130, 132, 24, 48, 1.05, 0))
        fxs.append(("proj", "f2", "bFel", 192, _ch(540, bs), 130, 132, 24, 48, 1.05, 0))
        fxs.append(("proj", "f3", "bGold", 130, _ch(294, bs), 130, 132, 24, 48, 1.05, 0))
        fxs.append(("burst", "fw1", "bFirework", 130, 132, 48, 20, 1.65, 0))
        fxs.append(("burst", "fw2", "bClash", 74, 174, 54, 18, 1.1, 20))
        fxs.append(("burst", "fw3", "bClash", 186, 174, 54, 18, 1.1, -20))
        fxs.append(("ring", "r1", 130, 132, 48, "#fef08a", 49, 24, 2.2))

    return actors, fxs, static_fx, bubbles


def build_fight_scene(fight_mode, bs, sprites_meta, sprites_b64):
    actors, fxs, static_fx, bubbles = _scene_spec(fight_mode, bs)
    css_parts = []
    svg_parts = [f'<ellipse cx="130" cy="410" rx="{round(120 * bs, 1)}" ry="{round(296 * bs, 1)}" fill="url(#auraArena)"/>']
    svg_parts.extend(static_fx)

    for fx in fxs:
        kind = fx[0]
        if kind == "burst":
            _, pref, href, x, y, t_hit, dur, smax, rot = fx
            c, s, _ = _burst_fx(pref, href, x, y, t_hit, dur, smax, rot)
            css_parts.append(c)
            svg_parts.append(s)
        elif kind == "ring":
            _, pref, x, y, r, stroke, t_hit, dur, send = fx
            c, s, _ = _ring_fx(pref, x, y, r, stroke, t_hit, dur, send)
            css_parts.append(c)
            svg_parts.append(s)
        elif kind == "proj":
            _, pref, href, x1, y1, x2, y2, ts, te, sc, spin = fx
            c, s, _ = _proj_fx(pref, href, x1, y1, x2, y2, ts, te, sc, spin)
            css_parts.append(c)
            svg_parts.append(s)
        elif kind == "beam":
            _, pref, x1, y1, x2, y2, w, gid, core, ts, tp, th, te, py = fx
            c, s, _ = _beam_fx(pref, x1, y1, x2, y2, w, gid, core, ts, tp, th, te, py)
            css_parts.append(c)
            svg_parts.append(s)
        elif kind == "flash":
            _, pref, col, t_hit, pop = fx
            c, s, _, _ = _flash_rect_fx(pref, col, t_hit, pop)
            css_parts.append(c)
            svg_parts.append(s)
        elif kind == "custom_move":
            _, pref, href, frames = fx
            c = _fx_css(pref, frames)
            css_parts.append(c)
            f0 = frames[0]
            tr0 = f' transform="translate({_fmt_num(f0[1])},{_fmt_num(f0[2])}) rotate({_fmt_num(f0[3])}) scale({_fmt_num(f0[4])},{_fmt_num(f0[5])})"'
            svg_parts.append(f'<g class="fx-{pref}" opacity="{_fmt_num(f0[6])}"{tr0}><use href="#{href}"/></g>')

    for pref, wps, mw, mh, aura_pref in actors:
        m_css = _actor_motion_css(pref, wps)
        p_css, poses, pose_map = _actor_pose_css(pref, wps)
        css_parts.append(m_css)
        css_parts.append(p_css)

        nw0 = _normalize_waypoints(wps)[0]
        _, x0, y0, r0, sx0, sy0, init_pose, op0 = nw0
        tr0 = f' transform="translate({_fmt_num(x0)},{_fmt_num(y0)}) rotate({_fmt_num(r0)}) scale({_fmt_num(sx0)},{_fmt_num(sy0)})"'
        imgs = []
        for pk in poses:
            dw, dh = _fit_dim(sprites_meta[pk], mw, mh)
            href = f"data:image/webp;base64,{sprites_b64[pk]}"
            if len(poses) == 1:
                imgs.append(f'<image x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" width="{dw}" height="{dh}" href="{href}"/>')
            else:
                pidx = pose_map[pk]
                op = 1 if pk == init_pose else 0
                imgs.append(
                    f'<image class="p-{pref}-{pidx}" opacity="{op}" x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" '
                    f'width="{dw}" height="{dh}" href="{href}"/>'
                )
        extra = ""
        if pref in bubbles:
            brad, bcy, bframes = bubbles[pref]
            bc, bs_svg, _ = _bubble_fx(f"bub-{pref}", brad, bcy, bframes)
            css_parts.append(bc)
            extra = bs_svg
        aura = _aura_markup(aura_pref, scale_val=max(0.75, mh / 108.0), cy=-6.0)
        svg_parts.append(f'<g class="act-{pref}" opacity="{_fmt_num(op0)}"{tr0}>{aura}{"".join(imgs)}{extra}</g>')

    return "".join(css_parts), "".join(svg_parts)


def _eval_linear(frames, pct):
    fs = sorted(frames, key=lambda f: f[0])
    if pct <= fs[0][0]:
        return fs[0][1:]
    if pct >= fs[-1][0]:
        return fs[-1][1:]
    for i in range(len(fs) - 1):
        a, b = fs[i], fs[i + 1]
        if a[0] <= pct <= b[0]:
            span = max(1e-6, b[0] - a[0])
            u = (pct - a[0]) / span
            return tuple(a[j] + (b[j] - a[j]) * u for j in range(1, len(a)))
    return fs[-1][1:]


def _eval_actor(wps, pct):
    nw = _normalize_waypoints(wps)
    if pct <= nw[0][0]:
        _, x, y, rot, sx, sy, pk, op = nw[0]
        return x, y, rot, sx, sy, pk, op
    if pct >= nw[-1][0]:
        _, x, y, rot, sx, sy, pk, op = nw[-1]
        return x, y, rot, sx, sy, pk, op
    for i in range(len(nw) - 1):
        a, b = nw[i], nw[i + 1]
        if a[0] <= pct <= b[0]:
            span = max(1e-6, b[0] - a[0])
            u = (pct - a[0]) / span
            return (
                a[1] + (b[1] - a[1]) * u,
                a[2] + (b[2] - a[2]) * u,
                a[3] + (b[3] - a[3]) * u,
                a[4] + (b[4] - a[4]) * u,
                a[5] + (b[5] - a[5]) * u,
                a[6],
                a[7] + (b[7] - a[7]) * u,
            )
    _, x, y, rot, sx, sy, pk, op = nw[-1]
    return x, y, rot, sx, sy, pk, op


def render_snapshot_svg(fight_mode, t_frac, bs, sprites_meta, sprites_b64):
    pct = (t_frac % 1.0) * 100.0
    actors, fxs, static_fx, bubbles = _scene_spec(fight_mode, bs)
    parts = [f'<ellipse cx="130" cy="410" rx="{round(120 * bs, 1)}" ry="{round(296 * bs, 1)}" fill="url(#auraArena)"/>']
    parts.extend(static_fx)

    for fx in fxs:
        kind = fx[0]
        if kind == "burst":
            _, pref, href, x, y, t_hit, dur, smax, rot = fx
            _, _, frames = _burst_fx(pref, href, x, y, t_hit, dur, smax, rot)
            fx_x, fx_y, fx_r, fx_sx, fx_sy, fx_op = _eval_linear(frames, pct)
            if fx_op > 0.02:
                parts.append(f'<g opacity="{_fmt_num(fx_op)}" transform="translate({_fmt_num(fx_x)},{_fmt_num(fx_y)}) rotate({_fmt_num(fx_r)}) scale({_fmt_num(fx_sx)},{_fmt_num(fx_sy)})"><use href="#{href}"/></g>')
        elif kind == "ring":
            _, pref, x, y, r, stroke, t_hit, dur, send = fx
            _, _, frames = _ring_fx(pref, x, y, r, stroke, t_hit, dur, send)
            fx_x, fx_y, fx_r, fx_sx, fx_sy, fx_op = _eval_linear(frames, pct)
            if fx_op > 0.02:
                parts.append(f'<g opacity="{_fmt_num(fx_op)}" transform="translate({_fmt_num(fx_x)},{_fmt_num(fx_y)}) scale({_fmt_num(fx_sx)},{_fmt_num(fx_sy)})"><circle r="{r}" fill="none" stroke="{stroke}" stroke-width="2.6"/></g>')
        elif kind == "proj":
            _, pref, href, x1, y1, x2, y2, ts, te, sc, spin = fx
            _, _, frames = _proj_fx(pref, href, x1, y1, x2, y2, ts, te, sc, spin)
            fx_x, fx_y, fx_r, fx_sx, fx_sy, fx_op = _eval_linear(frames, pct)
            if fx_op > 0.02:
                parts.append(f'<g opacity="{_fmt_num(fx_op)}" transform="translate({_fmt_num(fx_x)},{_fmt_num(fx_y)}) rotate({_fmt_num(fx_r)}) scale({_fmt_num(fx_sx)},{_fmt_num(fx_sy)})"><use href="#{href}"/></g>')
        elif kind == "beam":
            _, pref, x1, y1, x2, y2, w, gid, core, ts, tp, th, te, py = fx
            _, _, frames = _beam_fx(pref, x1, y1, x2, y2, w, gid, core, ts, tp, th, te, py)
            fx_x, fx_y, fx_r, fx_sx, fx_sy, fx_op = _eval_linear(frames, pct)
            if fx_op > 0.02:
                dist = round(max(4.0, math.hypot(x2 - x1, y2 - y1)), 1)
                half = round(w * 0.5, 1)
                chalf = round(w * 0.2, 1)
                cw = round(w * 0.4, 1)
                parts.append(
                    f'<g opacity="{_fmt_num(fx_op)}" transform="translate({_fmt_num(fx_x)},{_fmt_num(fx_y)}) rotate({_fmt_num(fx_r)}) scale({_fmt_num(fx_sx)},{_fmt_num(fx_sy)})">'
                    f'<rect x="0" y="{-half}" width="{dist}" height="{round(w, 1)}" rx="{half}" fill="url(#{gid})"/>'
                    f'<rect x="0" y="{-chalf}" width="{dist}" height="{cw}" rx="{chalf}" fill="{core}" fill-opacity="0.88"/>'
                    "</g>"
                )
        elif kind == "flash":
            _, pref, col, t_hit, pop = fx
            _, _, frames, _ = _flash_rect_fx(pref, col, t_hit, pop)
            _, _, _, _, _, fx_op = _eval_linear(frames, pct)
            if fx_op > 0.02:
                parts.append(f'<rect x="0" y="0" width="260" height="760" fill="{col}" opacity="{_fmt_num(fx_op)}"/>')
        elif kind == "custom_move":
            _, pref, href, frames = fx
            fx_x, fx_y, fx_r, fx_sx, fx_sy, fx_op = _eval_linear(frames, pct)
            if fx_op > 0.02:
                parts.append(f'<g opacity="{_fmt_num(fx_op)}" transform="translate({_fmt_num(fx_x)},{_fmt_num(fx_y)}) rotate({_fmt_num(fx_r)}) scale({_fmt_num(fx_sx)},{_fmt_num(fx_sy)})"><use href="#{href}"/></g>')

    for pref, wps, mw, mh, aura_pref in actors:
        x, y, rot, sx, sy, pk, op = _eval_actor(wps, pct)
        if op <= 0.02:
            continue
        dw, dh = _fit_dim(sprites_meta[pk], mw, mh)
        href = f"data:image/webp;base64,{sprites_b64[pk]}"
        aura = f'<g opacity="0.6" transform="translate(0,-6) scale({round(max(0.75, mh / 108.0), 2)})"><use href="#{aura_pref}1"/></g>'
        bub = ""
        if pref in bubbles:
            brad, bcy, bframes = bubbles[pref]
            bsx, bsy, bop = _eval_linear(bframes, pct)
            if bop > 0.02:
                rx = round(brad * 0.22, 1)
                ry = round(brad * 0.12, 1)
                hx = round(-brad * 0.34, 1)
                hy = round(bcy - brad * 0.34, 1)
                bub = (
                    f'<g opacity="{_fmt_num(bop)}" transform="translate(0,{bcy}) scale({_fmt_num(bsx)},{_fmt_num(bsy)}) translate(0,{-bcy})">'
                    f'<circle cx="0" cy="{bcy}" r="{brad}" fill="url(#bubFill)" stroke="#e9d5ff" stroke-width="2" stroke-opacity="0.9"/>'
                    f'<ellipse cx="{hx}" cy="{hy}" rx="{rx}" ry="{ry}" fill="#ffffff" fill-opacity="0.52" transform="rotate(-25)"/>'
                    "</g>"
                )
        parts.append(
            f'<g opacity="{_fmt_num(op)}" transform="translate({_fmt_num(x)},{_fmt_num(y)}) rotate({_fmt_num(rot)}) scale({_fmt_num(sx)},{_fmt_num(sy)})">'
            f'{aura}<image x="{round(-dw / 2, 1)}" y="{round(-dh, 1)}" width="{dw}" height="{dh}" href="{href}"/>{bub}</g>'
        )

    return "".join(parts)
