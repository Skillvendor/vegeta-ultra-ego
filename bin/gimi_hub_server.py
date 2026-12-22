#!/usr/bin/env python3
import argparse
import base64
import datetime
import glob
import json
import os
import random
import shutil
import subprocess
import sys
import threading
import time

APP_URI = "ui://gimi-studio/hub.html"
DEFAULT_PROTOCOL = "2024-11-05"

HUB_CHIBIS = ("chibi_moon", "chibi_code", "chibi_boba", "chibi_nap")
ASSIST_CHIBIS = ("chibi_chase", "chibi_check")
ASSIST_POSES = (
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

CHAT_BG_OPACITY = {
    "off": None,
    "subtle": 0.22,
    "balanced": 0.34,
    "vivid": 0.48,
}

ACTION_MODES = ("auto", "moon", "code", "boba", "nap", "hunt", "juggle", "ribbon", "cheer")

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

RATES_PER_M = {
    "neon": (2.50, 0.25, 15.00),
    "helium": (0.50, 0.05, 3.00),
    "claude": (5.00, 0.50, 25.00),
}


def _model_family_and_tier(model_raw):
    low = (model_raw or "").lower()
    if any(k in low for k in ("claude", "opus", "sonnet", "gpt", "o3", "o4")):
        return "claude", "claude", 200000
    if any(k in low for k in ("helium", "flash", "lite", "hydrogen")):
        return "gemini", "helium", 512000
    return "gemini", "neon", 512000


def _pretty_model(model_raw):
    raw = (model_raw or "").strip()
    if not raw:
        return "Gemini"
    low = raw.lower()
    if "gemini-4-neon" in low:
        return "Gemini 4 Neon"
    if "gemini-neon" in low:
        return "Gemini Neon"
    if "orchestrator-neon" in low or "orchestrator (neon)" in low:
        return "Orchestrator Neon"
    if "orchestrator-carbon" in low or "orchestrator (carbon)" in low:
        return "Orchestrator Carbon"
    if "gemini-helium" in low:
        return "Gemini Helium"
    if "gemini-carbon" in low:
        return "Gemini Carbon"
    if "gemini-hydrogen" in low:
        return "Gemini Hydrogen"
    if "flash" in low:
        return "Gemini Flash"
    if "opus" in low:
        return "Claude Opus"
    if "sonnet" in low:
        return "Claude Sonnet"
    parts = [p.capitalize() for p in raw.replace("_", "-").split("-") if p and p != "agy"]
    return " ".join(parts[:3]) or "Gemini"


def _est_tokens(val):
    if val is None:
        return 0
    if isinstance(val, str):
        return max(1, len(val) // 4) if val else 0
    try:
        s = json.dumps(val, ensure_ascii=False)
    except Exception:
        s = str(val)
    return max(1, len(s) // 4) if s else 0


def _calc_cost(inp, cache_read, out, tier):
    r_in, r_cache, r_out = RATES_PER_M[tier]
    actual = (inp * r_in + cache_read * r_cache + out * r_out) / 1000000.0
    saved = (cache_read * max(0.0, r_in - r_cache)) / 1000000.0
    return actual, saved


def _format_countdown(iso_str):
    if not iso_str:
        return ""
    try:
        txt = iso_str.replace("Z", "+00:00")
        dt = datetime.datetime.fromisoformat(txt)
        now = datetime.datetime.now(datetime.timezone.utc)
        secs = int((dt - now).total_seconds())
        if secs <= 0:
            return "soon"
        days = secs // 86400
        hours = (secs % 86400) // 3600
        mins = (secs % 3600) // 60
        if days > 0:
            return f"{days}d {hours}h"
        if hours > 0:
            return f"{hours}h {mins}m"
        return f"{max(1, mins)}m"
    except Exception:
        return ""


def _empty_bucket():
    return {"inp": 0, "cache": 0, "out": 0, "cost": 0.0, "saved": 0.0, "convs": 0}


def _add_bucket(dst, src):
    dst["inp"] += src["inp"]
    dst["cache"] += src["cache"]
    dst["out"] += src["out"]
    dst["cost"] += src["cost"]
    dst["saved"] += src["saved"]


def _parse_transcript(path):
    st = os.stat(path)
    conv_id = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(path))))
    title_hint = ""
    steps = 0
    user_turns = 0
    tool_calls = 0
    compaction_count = 0
    compacted_saved = 0
    last_model = ""
    last_input = 0
    last_cache = 0
    last_output = 0
    seg_user = 0
    seg_reply = 0
    seg_tool = 0
    seg_system = 0
    prev_ctx = 0
    fams = {"gemini": _empty_bucket(), "claude": _empty_bucket(), "all": _empty_bucket()}

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for raw_line in f:
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                obj = json.loads(raw_line)
            except Exception:
                continue
            steps += 1
            tp = obj.get("type") or ""
            if tp == "USER_INPUT":
                user_turns += 1
                txt = obj.get("content") or ""
                if not title_hint and isinstance(txt, str):
                    clean = " ".join(txt.replace("\n", " ").split())
                    if clean:
                        title_hint = clean[:44] + ("…" if len(clean) > 44 else "")
                seg_user += _est_tokens(txt)
            elif tp == "GENERIC":
                seg_tool += _est_tokens(obj.get("content"))
            elif tp == "SYSTEM_MESSAGE":
                seg_system += _est_tokens(obj.get("content"))
            elif tp == "CHECKPOINT":
                compaction_count += 1
                cp_in = int(obj.get("input_tokens") or 0)
                cp_cache = int(obj.get("cache_read_tokens") or 0)
                cp_out = int(obj.get("output_tokens") or 0)
                cp_ctx = cp_in + cp_cache
                basis = prev_ctx if prev_ctx > 0 else cp_ctx
                if basis > cp_out:
                    compacted_saved += max(0, basis - max(4000, cp_out * 2))
                seg_user = 0
                seg_reply = 0
                seg_tool = 0
                seg_system = _est_tokens(obj.get("content"))
                fam, tier, _ = _model_family_and_tier(last_model)
                c_val, c_sav = _calc_cost(cp_in, cp_cache, cp_out, tier)
                delta = {"inp": cp_in, "cache": cp_cache, "out": cp_out, "cost": c_val, "saved": c_sav}
                _add_bucket(fams[fam], delta)
                _add_bucket(fams["all"], delta)
            elif tp == "PLANNER_RESPONSE":
                model = obj.get("model") or last_model
                last_model = model
                inp = int(obj.get("input_tokens") or 0)
                cache_r = int(obj.get("cache_read_tokens") or 0)
                out = int(obj.get("output_tokens") or 0)
                last_input = inp
                last_cache = cache_r
                last_output = out
                prev_ctx = inp + cache_r
                tc_list = obj.get("tool_calls")
                if isinstance(tc_list, list):
                    tool_calls += len(tc_list)
                    seg_tool += _est_tokens(tc_list)
                seg_reply += out if out > 0 else _est_tokens(obj.get("content"))
                fam, tier, _ = _model_family_and_tier(model)
                c_val, c_sav = _calc_cost(inp, cache_r, out, tier)
                delta = {"inp": inp, "cache": cache_r, "out": out, "cost": c_val, "saved": c_sav}
                _add_bucket(fams[fam], delta)
                _add_bucket(fams["all"], delta)

    fam, _, ctx_limit = _model_family_and_tier(last_model)
    current_ctx = last_input + last_cache
    if current_ctx > ctx_limit and fam == "gemini":
        ctx_limit = 1000000
    used_est = seg_user + seg_reply + seg_tool
    if current_ctx >= used_est:
        br_user = seg_user
        br_reply = seg_reply
        br_tool = seg_tool
        br_system = max(0, current_ctx - used_est)
    elif used_est > 0 and current_ctx > 0:
        sc = current_ctx / float(used_est)
        br_user = int(seg_user * sc)
        br_reply = int(seg_reply * sc)
        br_tool = int(seg_tool * sc)
        br_system = max(0, current_ctx - br_user - br_reply - br_tool)
    else:
        br_user = seg_user
        br_reply = seg_reply
        br_tool = seg_tool
        br_system = seg_system
    denom = last_input + last_cache
    cache_hit_pct = round((last_cache / float(denom)) * 100.0, 1) if denom > 0 else 0.0
    for k in ("gemini", "claude", "all"):
        if fams[k]["inp"] + fams[k]["cache"] + fams[k]["out"] > 0:
            fams[k]["convs"] = 1

    return {
        "convId": conv_id,
        "path": path,
        "mtime": st.st_mtime,
        "size": st.st_size,
        "titleHint": title_hint or conv_id[:8],
        "modelRaw": last_model,
        "modelLabel": _pretty_model(last_model),
        "modelFamily": fam,
        "contextLimit": ctx_limit,
        "currentContext": current_ctx,
        "lastInput": last_input,
        "lastCacheRead": last_cache,
        "lastOutput": last_output,
        "lastCacheHitPct": cache_hit_pct,
        "compactionCount": compaction_count,
        "compactedSaved": compacted_saved,
        "breakdown": {
            "user": br_user,
            "reply": br_reply,
            "tool": br_tool,
            "system": br_system,
        },
        "steps": steps,
        "userTurns": user_turns,
        "toolCalls": tool_calls,
        "families": fams,
    }


class GimiHubServer:
    def __init__(self, plugin_root, data_dir, static_default=False):
        self.plugin_root = os.path.abspath(plugin_root)
        self.hub_assets = os.path.join(self.plugin_root, "assets", "gimi_hub")
        self.assist_gimi_dir = os.path.join(self.plugin_root, "assets", "assistant", "gimi")
        self.data_dir = os.path.abspath(data_dir)
        self.state_path = os.path.join(self.data_dir, "gimi_hub_state.json")
        self.html_path = os.path.join(self.plugin_root, "app", "gimi-hub.html")
        self.theme_path = os.path.join(self.plugin_root, "themes", "gimi-studio.json")
        self.lock = threading.RLock()
        self.transcript_cache = {}
        self.quota_cache = None
        self.quota_ts = 0.0
        self.quota_loading = False
        self.quota_error = ""
        self.last_reaction = ""

        os.makedirs(self.data_dir, exist_ok=True)
        self.state = self._load_state()
        self._write_theme_json(self.state["chatBgOpacity"])
        if not static_default:
            self._trigger_quota_refresh(force=False)

    def _default_state(self):
        return {
            "petSize": "little",
            "actionMode": "auto",
            "hearts": 0,
            "chatBgOpacity": "balanced",
            "selectedConvId": "",
            "valueTab": "auto",
            "quotaTab": "gemini",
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
                sys.stderr.write(f"Failed to load gimi_hub_state.json: {exc}\n")
        if st.get("petSize") not in ("little", "big"):
            st["petSize"] = "little"
        if st.get("actionMode") not in ACTION_MODES:
            st["actionMode"] = "auto"
        try:
            st["hearts"] = max(0, int(st.get("hearts", 0)))
        except Exception:
            st["hearts"] = 0
        if st.get("chatBgOpacity") not in CHAT_BG_OPACITY:
            st["chatBgOpacity"] = "balanced"
        if not isinstance(st.get("selectedConvId"), str):
            st["selectedConvId"] = ""
        if st.get("valueTab") not in ("auto", "gemini", "claude"):
            st["valueTab"] = "auto"
        if st.get("quotaTab") not in ("gemini", "claude"):
            st["quotaTab"] = "gemini"
        return st

    def _save_state(self):
        tmp = self.state_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)
        os.replace(tmp, self.state_path)

    def _write_theme_json(self, bg_key):
        wallpapers = {
            "home": {
                "src": "assets/gimi_hub/home-bg.webp",
                "rendering": "auto",
                "opacity": 1,
            }
        }
        op = CHAT_BG_OPACITY.get(bg_key)
        if op is not None:
            wallpapers["chat"] = {
                "src": "assets/gimi_hub/chat-bg.webp",
                "rendering": "auto",
                "opacity": op,
            }
        theme_obj = {
            "id": "gimi-studio",
            "label": "Gimi Studio — Cosmic Companion",
            "mode": "dark",
            "seeds": {"homeGlow": "#38bdf826"},
            "wallpapers": wallpapers,
        }
        os.makedirs(os.path.dirname(self.theme_path), exist_ok=True)
        tmp = self.theme_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(theme_obj, f, indent=2)
            f.write("\n")
        os.replace(tmp, self.theme_path)

    def _find_agy_bin(self):
        found = shutil.which("agy")
        if found:
            return found
        for cand in (
            os.path.expanduser("~/.local/bin/agy"),
            "/opt/homebrew/bin/agy",
            "/usr/local/bin/agy",
        ):
            if os.path.isfile(cand) and os.access(cand, os.X_OK):
                return cand
        return ""

    def _parse_quota_json(self, raw_text):
        data = json.loads(raw_text)
        groups = (((data.get("command") or {}).get("data") or {}).get("groups") or [])
        parsed = {"gemini": [], "claude": []}
        for grp in groups:
            gname = (grp.get("name") or "").lower()
            key = "gemini" if "gemini" in gname else "claude"
            for b in grp.get("buckets") or []:
                rem = float(b.get("remaining_fraction", 1.0))
                pct = max(0.0, min(100.0, round(rem * 100.0, 1)))
                win = b.get("window") or ""
                label = "Weekly limit" if win == "weekly" else ("5h limit" if win == "5h" else (b.get("name") or win))
                parsed[key].append(
                    {
                        "id": b.get("id") or win,
                        "window": win,
                        "label": label,
                        "pct": pct,
                        "resetTime": b.get("reset_time") or "",
                        "resetLabel": _format_countdown(b.get("reset_time") or ""),
                        "description": b.get("description") or "",
                    }
                )
        return parsed

    def _fetch_quotas_sync(self):
        agy_bin = self._find_agy_bin()
        if not agy_bin:
            with self.lock:
                self.quota_error = "agy CLI not found"
                self.quota_loading = False
            return
        try:
            res = subprocess.run(
                [agy_bin, "usage", "--json"],
                capture_output=True,
                text=True,
                timeout=14,
            )
            if res.returncode != 0 or not res.stdout.strip():
                raise RuntimeError((res.stderr or "usage query failed").strip()[:120])
            parsed = self._parse_quota_json(res.stdout)
            with self.lock:
                self.quota_cache = parsed
                self.quota_ts = time.time()
                self.quota_error = ""
                self.quota_loading = False
        except Exception as exc:
            with self.lock:
                self.quota_error = str(exc)[:120]
                self.quota_loading = False

    def _trigger_quota_refresh(self, force=False):
        with self.lock:
            now = time.time()
            if self.quota_loading:
                return
            if not force and self.quota_cache is not None and (now - self.quota_ts) < 60.0:
                return
            self.quota_loading = True
        threading.Thread(target=self._fetch_quotas_sync, daemon=True).start()

    def _transcript_paths(self):
        roots = (
            os.path.expanduser("~/.gemini/antigravity/brain"),
            os.path.expanduser("~/.gemini/antigravity-cli/brain"),
            os.path.expanduser("~/.gemini/antigravity-ide/brain"),
        )
        found = []
        for root in roots:
            if not os.path.isdir(root):
                continue
            found.extend(glob.glob(os.path.join(root, "*", ".system_generated", "logs", "transcript.jsonl")))
        return found

    def _scan_transcripts(self):
        now = time.time()
        cutoff = now - 7 * 86400
        entries = []
        for path in self._transcript_paths():
            try:
                st = os.stat(path)
            except OSError:
                continue
            if st.st_size <= 0:
                continue
            ckey = (path, st.st_mtime, st.st_size)
            rec = self.transcript_cache.get(path)
            if rec is None or rec[0] != ckey:
                try:
                    parsed = _parse_transcript(path)
                except Exception:
                    continue
                self.transcript_cache[path] = (ckey, parsed)
            else:
                parsed = rec[1]
            entries.append(parsed)
        entries.sort(key=lambda r: r["mtime"], reverse=True)

        cycle = {"gemini": _empty_bucket(), "claude": _empty_bucket(), "all": _empty_bucket()}
        for e in entries:
            if e["mtime"] < cutoff:
                continue
            for k in ("gemini", "claude", "all"):
                _add_bucket(cycle[k], e["families"][k])
                cycle[k]["convs"] += e["families"][k]["convs"]

        return entries, cycle

    def _load_sprites_payload(self):
        sprites = {}
        dims = {}
        chibi_meta_path = os.path.join(self.hub_assets, "chibi_sprites.json")
        chibi_meta = {}
        if os.path.exists(chibi_meta_path):
            with open(chibi_meta_path, "r", encoding="utf-8") as f:
                chibi_meta = json.load(f)
        for key in HUB_CHIBIS:
            p = os.path.join(self.hub_assets, f"{key}.webp")
            if os.path.exists(p):
                with open(p, "rb") as f:
                    sprites[key] = base64.b64encode(f.read()).decode("ascii")
                dims[key] = chibi_meta.get(key, [220, 220])
        gimi_meta_path = os.path.join(self.assist_gimi_dir, "gimi_sprites.json")
        gimi_meta = {}
        if os.path.exists(gimi_meta_path):
            with open(gimi_meta_path, "r", encoding="utf-8") as f:
                gimi_meta = json.load(f)
        for key in ASSIST_CHIBIS + ASSIST_POSES:
            p = os.path.join(self.assist_gimi_dir, f"{key}.webp")
            if os.path.exists(p):
                with open(p, "rb") as f:
                    sprites[key] = base64.b64encode(f.read()).decode("ascii")
                dims[key] = gimi_meta.get(key, [180, 220])
        return {"sprites": sprites, "dims": dims}

    def stats_payload(self):
        self._trigger_quota_refresh(force=False)
        entries, cycle = self._scan_transcripts()
        now = time.time()
        with self.lock:
            sel_id = self.state["selectedConvId"]
            chosen = None
            if sel_id:
                for e in entries:
                    if e["convId"] == sel_id:
                        chosen = e
                        break
            if chosen is None and entries:
                chosen = entries[0]

            conv_list = [
                {
                    "id": e["convId"],
                    "title": e["titleHint"],
                    "model": e["modelLabel"],
                    "ageSeconds": max(0, int(now - e["mtime"])),
                    "steps": e["steps"],
                }
                for e in entries[:14]
            ]

            if chosen is not None:
                age_s = max(0, int(now - chosen["mtime"]))
                ctx_limit = chosen["contextLimit"]
                cur_ctx = chosen["currentContext"]
                pct = round(min(100.0, (cur_ctx / float(ctx_limit)) * 100.0), 1) if ctx_limit > 0 else 0.0
                active_ctx = {
                    "convId": chosen["convId"],
                    "title": chosen["titleHint"],
                    "model": chosen["modelLabel"],
                    "modelFamily": chosen["modelFamily"],
                    "pct": pct,
                    "current": cur_ctx,
                    "limit": ctx_limit,
                    "lastCacheHitPct": chosen["lastCacheHitPct"],
                    "lastCacheRead": chosen["lastCacheRead"],
                    "lastInput": chosen["lastInput"],
                    "lastOutput": chosen["lastOutput"],
                    "compactionCount": chosen["compactionCount"],
                    "compactedSaved": chosen["compactedSaved"],
                    "breakdown": chosen["breakdown"],
                    "steps": chosen["steps"],
                    "userTurns": chosen["userTurns"],
                    "toolCalls": chosen["toolCalls"],
                    "ageSeconds": age_s,
                    "isActive": age_s < 25,
                }
                conv_vals = chosen["families"]
            else:
                active_ctx = {
                    "convId": "",
                    "title": "No local transcripts yet",
                    "model": "Gemini",
                    "modelFamily": "gemini",
                    "pct": 0.0,
                    "current": 0,
                    "limit": 512000,
                    "lastCacheHitPct": 0.0,
                    "lastCacheRead": 0,
                    "lastInput": 0,
                    "lastOutput": 0,
                    "compactionCount": 0,
                    "compactedSaved": 0,
                    "breakdown": {"user": 0, "reply": 0, "tool": 0, "system": 0},
                    "steps": 0,
                    "userTurns": 0,
                    "toolCalls": 0,
                    "ageSeconds": 9999,
                    "isActive": False,
                }
                conv_vals = {"gemini": _empty_bucket(), "claude": _empty_bucket(), "all": _empty_bucket()}

            def _round_b(b):
                return {
                    "inp": b["inp"],
                    "cache": b["cache"],
                    "out": b["out"],
                    "cost": round(b["cost"], 2),
                    "saved": round(b["saved"], 2),
                    "convs": b["convs"],
                }

            quotas_out = None
            if self.quota_cache is not None:
                quotas_out = {"gemini": [], "claude": []}
                for fk in ("gemini", "claude"):
                    for item in self.quota_cache.get(fk, []):
                        copy_item = dict(item)
                        copy_item["resetLabel"] = _format_countdown(item.get("resetTime") or "")
                        quotas_out[fk].append(copy_item)

            return {
                "config": dict(self.state),
                "context": active_ctx,
                "conversations": conv_list,
                "apiValue": {
                    "conversation": {k: _round_b(conv_vals[k]) for k in ("all", "gemini", "claude")},
                    "cycle": {k: _round_b(cycle[k]) for k in ("all", "gemini", "claude")},
                },
                "quotas": {
                    "data": quotas_out,
                    "loading": self.quota_loading,
                    "error": self.quota_error,
                    "updatedAt": int(self.quota_ts) if self.quota_ts > 0 else 0,
                },
                "reaction": self.last_reaction,
                "serverNowTs": int(now),
            }

    def _tool_result(self, text, payload):
        return {
            "content": [{"type": "text", "text": text}],
            "structuredContent": payload,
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
                    "serverInfo": {"name": "gimi-studio", "version": "19.0.0"},
                },
            }

        if method == "notifications/initialized":
            return None

        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        if method == "tools/list":
            tools = [
                {
                    "name": "open_gimi_studio",
                    "title": "Gimi Studio",
                    "description": "Open the pinned right-hand Gimi Studio companion & live stats panel (Little/Big Gimi, live Context bar, API-equivalent value, and Model Quotas).",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {
                        "ui": {"resourceUri": APP_URI},
                        "com.google.antigravity/ui": {
                            "entrypoints": [
                                {"type": "aux_pane", "title": "Gimi Studio", "hideFloatingComposer": True},
                                {"type": "global", "title": "Gimi Studio"},
                            ]
                        },
                    },
                },
                {
                    "name": "get_gimi_sprites",
                    "title": "Get Gimi Studio Sprites",
                    "description": "Fetch the bundled Little & Big Gimi sprite pack.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "get_gimi_stats",
                    "title": "Get Gimi Studio Stats",
                    "description": "Fetch live context usage, API-equivalent value, model quotas, and companion state.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "pet_gimi",
                    "title": "Pet Gimi",
                    "description": "Increment Gimi's affinity heart counter and return a reaction.",
                    "inputSchema": {"type": "object", "properties": {}},
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "set_gimi_hub_config",
                    "title": "Configure Gimi Studio",
                    "description": "Update pet size, action mode, chat wallpaper opacity, selected conversation, or active tabs.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "petSize": {"type": "string", "enum": ["little", "big"]},
                            "actionMode": {"type": "string", "enum": list(ACTION_MODES)},
                            "chatBgOpacity": {"type": "string", "enum": list(CHAT_BG_OPACITY.keys())},
                            "selectedConvId": {"type": "string"},
                            "valueTab": {"type": "string", "enum": ["auto", "gemini", "claude"]},
                            "quotaTab": {"type": "string", "enum": ["gemini", "claude"]},
                        },
                    },
                    "_meta": {"ui": {"visibility": ["app"]}},
                },
                {
                    "name": "refresh_gimi_quotas",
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
            if tname == "open_gimi_studio":
                payload = self.stats_payload()
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(
                        f"Gimi Studio ready ({self.state['petSize']} Gimi, mode={self.state['actionMode']}, hearts={self.state['hearts']}).",
                        payload,
                    ),
                }
            if tname == "get_gimi_sprites":
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result("Sprites loaded.", self._load_sprites_payload()),
                }
            if tname == "get_gimi_stats":
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result("Stats updated.", self.stats_payload()),
                }
            if tname == "pet_gimi":
                with self.lock:
                    self.state["hearts"] += 1
                    self.last_reaction = random.choice(PET_REACTIONS)
                    self._save_state()
                payload = self.stats_payload()
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result(f"Petted Gimi! Hearts: {self.state['hearts']}", payload),
                }
            if tname == "set_gimi_hub_config":
                with self.lock:
                    if targs.get("petSize") in ("little", "big"):
                        self.state["petSize"] = targs["petSize"]
                    if targs.get("actionMode") in ACTION_MODES:
                        self.state["actionMode"] = targs["actionMode"]
                    if targs.get("chatBgOpacity") in CHAT_BG_OPACITY:
                        self.state["chatBgOpacity"] = targs["chatBgOpacity"]
                        self._write_theme_json(self.state["chatBgOpacity"])
                    if "selectedConvId" in targs and isinstance(targs["selectedConvId"], str):
                        self.state["selectedConvId"] = targs["selectedConvId"]
                    if targs.get("valueTab") in ("auto", "gemini", "claude"):
                        self.state["valueTab"] = targs["valueTab"]
                    if targs.get("quotaTab") in ("gemini", "claude"):
                        self.state["quotaTab"] = targs["quotaTab"]
                    self._save_state()
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result("Updated Gimi Studio config.", self.stats_payload()),
                }
            if tname == "refresh_gimi_quotas":
                self._fetch_quotas_sync()
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": self._tool_result("Model quotas refreshed.", self.stats_payload()),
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
                            "name": "Gimi Studio Hub",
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

    srv = GimiHubServer(args.plugin_root, args.data_dir, static_default=args.render_once)
    if args.render_once:
        sys.stderr.write("Rendered themes/gimi-studio.json\n")
        return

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
            sys.stderr.write(f"Gimi Studio RPC error: {exc}\n")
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
