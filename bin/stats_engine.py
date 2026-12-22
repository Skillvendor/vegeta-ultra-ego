import datetime
import glob
import json
import os
import shutil
import subprocess
import threading
import time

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


class LiveStatsEngine:
    def __init__(self, auto_fetch=True):
        self.lock = threading.RLock()
        self.transcript_cache = {}
        self.quota_cache = None
        self.quota_ts = 0.0
        self.quota_loading = False
        self.quota_error = ""
        if auto_fetch:
            self.trigger_quota_refresh(force=False)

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

    def refresh_quotas(self):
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

    def trigger_quota_refresh(self, force=False):
        with self.lock:
            now = time.time()
            if self.quota_loading:
                return
            if not force and self.quota_cache is not None and (now - self.quota_ts) < 60.0:
                return
            self.quota_loading = True
        threading.Thread(target=self.refresh_quotas, daemon=True).start()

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

    def snapshot(self, selected_conv_id=""):
        self.trigger_quota_refresh(force=False)
        entries, cycle = self._scan_transcripts()
        now = time.time()
        with self.lock:
            chosen = None
            if selected_conv_id:
                for e in entries:
                    if e["convId"] == selected_conv_id:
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
            }
