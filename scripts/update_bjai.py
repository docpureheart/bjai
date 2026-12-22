#!/usr/bin/env python3
"""
BJAI Automated Updater (GitHub Actions)
- Refreshes 15-year publication counts from OpenAlex (rotates across all 1,290 journals)
- Re-fits damped-trend ETS(A,Ad,N) forecasts with outlier dampening
- Automatically rolls baseYear / forecastYear forward (2026->2027F, 2027->2028F, ...)
- Prunes expired Special Issues (deadline < today) across all 1,290 journals
- Scans FT50, ABDC A*, and ABS 3/4/4* (502 journals) once a month via Gemini + Google Search Grounding
"""
import json
import math
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "bjai_data.json")
OPENALEX_MAILTO = os.environ.get("OPENALEX_MAILTO", "research@bjai.org")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
MAX_OPENALEX_REFRESH = int(os.environ.get("MAX_OPENALEX_REFRESH", "260"))
MAX_SI_SCAN_JOURNALS = int(os.environ.get("MAX_SI_SCAN_JOURNALS", "130"))
SI_SLEEP_SECONDS = float(os.environ.get("SI_SLEEP_SECONDS", "6.5"))
TODAY = date.today()


def http_get_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": f"BJAI-Autopilot/2.0 (mailto:{OPENALEX_MAILTO})"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def holt_damped_forecast(series, phi=0.85):
    ys = [max(0.0, float(v)) for v in series]
    n = len(ys)
    if n < 3 or sum(ys) == 0:
        return 0, 0, 0, None, None
    trailing = sorted(ys[-4:-1])
    med = trailing[len(trailing) // 2] if trailing else ys[-1]
    if med > 10 and ys[-1] > 2.5 * med:
        ys[-1] = med + 0.5 * (ys[-1] - med)

    best = (float("inf"), 0.4, 0.1, ys[-1])
    for al in (0.2, 0.35, 0.5, 0.65, 0.8):
        for be in (0.05, 0.15, 0.3):
            level = ys[0]
            trend = ys[1] - ys[0]
            sse = 0.0
            for t in range(1, n):
                pred = level + phi * trend
                err = ys[t] - pred
                sse += err * err
                prev_l = level
                level = al * ys[t] + (1 - al) * pred
                trend = be * (level - prev_l) + (1 - be) * phi * trend
            rmse = math.sqrt(sse / max(1, n - 1))
            f_next = max(0.0, level + phi * trend)
            if rmse < best[0]:
                best = (rmse, al, be, f_next)
    rmse, al, be, f_next = best
    f_int = int(round(f_next))
    lo = max(0, int(round(f_next - 1.96 * rmse)))
    hi = int(round(f_next + 1.96 * rmse))
    return f_int, lo, hi, al, be


def classify_signal(last_actual, f_next, prev_actual):
    if last_actual <= 0:
        return "Unverified"
    yoy = (f_next - last_actual) / last_actual
    if yoy >= 0.02:
        return "Expanding"
    if yoy <= -0.02:
        if prev_actual > 0 and last_actual < prev_actual:
            return "Contracting"
        return "Mean-Reverting"
    return "Stable"


def prune_expired_sis(journals):
    today_iso = TODAY.isoformat()
    pruned = 0
    for j in journals:
        sis = j.get("si") or []
        kept = []
        for s in sis:
            dl = (s.get("deadline") or "").strip()
            if dl and re.match(r"^\d{4}-\d{2}-\d{2}$", dl) and dl < today_iso:
                pruned += 1
                continue
            kept.append(s)
        j["si"] = kept
    return pruned


def scan_special_issues_with_gemini(journal_title, cfp_url):
    if not GEMINI_API_KEY:
        return []
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={GEMINI_API_KEY}"
    prompt = (
        f"Search for currently open Special Issues or Calls for Papers (submission deadline after {TODAY.isoformat()}) "
        f"for the academic journal '{journal_title}' (official portal: {cfp_url}). "
        "Return ONLY a JSON array of objects with keys: title, deadline (YYYY-MM-DD), deadlineLabel (e.g. '30 Jun 2027'), url, note (short 4-8 words). "
        "Include ONLY verified live calls with exact official URLs. Return [] if none found."
    )
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "tools": [{"google_search": {}}],
        "generationConfig": {"temperature": 0.1}
    }).encode("utf-8")
    req = urllib.request.Request(endpoint, data=body, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=35) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        m = re.search(r"\[.*\]", text, re.S)
        if not m:
            return []
        parsed = json.loads(m.group(0))
        valid = []
        for item in parsed:
            if not isinstance(item, dict):
                continue
            t = str(item.get("title", "")).strip()
            u = str(item.get("url", "")).strip()
            dl = str(item.get("deadline", "")).strip()
            if t and u.startswith("http") and (not dl or dl >= TODAY.isoformat()):
                valid.append({
                    "title": t,
                    "deadline": dl,
                    "deadlineLabel": str(item.get("deadlineLabel", dl)).strip(),
                    "url": u,
                    "note": str(item.get("note", "Open CFP")).strip()[:80],
                })
        return valid[:5]
    except Exception:
        return []


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        payload = json.load(f)

    journals = payload["journals"]
    base_year = TODAY.year if TODAY.month >= 11 else TODAY.year - 1
    forecast_year = base_year + 1
    years = list(range(base_year - 14, base_year + 1))
    week_idx = TODAY.isocalendar()[1]

    # 1. Prune expired Special Issues across all 1,290 journals
    pruned = prune_expired_sis(journals)
    print(f"Pruned {pruned} expired Special Issues.")

    # 2. Refresh OpenAlex counts (rotating weekly batch across all 1,290 journals)
    oa_start = (week_idx * MAX_OPENALEX_REFRESH) % max(1, len(journals))
    oa_batch = (journals[oa_start:] + journals[:oa_start])[:MAX_OPENALEX_REFRESH]
    refreshed = 0
    for j in oa_batch:
        oa_url = j.get("oa") or ""
        m = re.search(r"(S\d+)$", oa_url)
        if not m:
            continue
        sid = m.group(1)
        try:
            src = http_get_json(f"https://api.openalex.org/sources/{sid}?mailto={urllib.parse.quote(OPENALEX_MAILTO)}")
            by_yr = {int(x["year"]): int(x["works_count"]) for x in src.get("counts_by_year", [])}
            series = [by_yr.get(y, 0) for y in years]
            if sum(series) > 0:
                f_next, lo, hi, al, be = holt_damped_forecast(series)
                j["s"] = series
                j["f27"] = f_next
                j["lo"] = lo
                j["hi"] = hi
                j["al"] = al
                j["be"] = be
                j["sig"] = classify_signal(series[-1], f_next, series[-2])
                refreshed += 1
        except Exception:
            pass
        time.sleep(0.12)
    print(f"Refreshed OpenAlex counts for {refreshed}/{len(oa_batch)} journals (start={oa_start}).")

    # 3. Scan FT50 + ABDC A* + ABS 3/4/4* (502 journals) once a month (130/week)
    if GEMINI_API_KEY:
        priority = [
            j for j in journals
            if j.get("ft50") or j.get("abdc") == "A*" or j.get("abs") in ("3", "4", "4*")
        ]
        si_start = (week_idx * MAX_SI_SCAN_JOURNALS) % max(1, len(priority))
        si_batch = (priority[si_start:] + priority[:si_start])[:MAX_SI_SCAN_JOURNALS]
        added = 0
        for j in si_batch:
            found = scan_special_issues_with_gemini(j["t"], j.get("cfp") or j.get("hp") or "")
            if found:
                existing_urls = {s.get("url") for s in (j.get("si") or [])}
                for s in found:
                    if s["url"] not in existing_urls:
                        j.setdefault("si", []).append(s)
                        existing_urls.add(s["url"])
                        added += 1
            time.sleep(SI_SLEEP_SECONDS)
        print(f"Discovered {added} new Special Issues across {len(si_batch)} priority journals (pool={len(priority)}).")
    else:
        print("GEMINI_API_KEY not set; skipping AI Special Issues scan.")

    payload["lastUpdated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload["baseYear"] = base_year
    payload["forecastYear"] = forecast_year
    payload["years"] = years

    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"), ensure_ascii=False)
    print("Saved updated bjai_data.json.")


if __name__ == "__main__":
    main()
