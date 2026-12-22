#!/usr/bin/env python3
"""
Weekly BJAI Full-Model Autopilot Updater (All 1,290 Journals)
- Fetches updated 15-year annual counts from OpenAlex API
- Re-runs Holt's Damped Trend ETS(A,Ad,N) (phi=0.85) with adaptive outlier dampening
- Re-computes expansion probability (sigmoid on standardized trend + momentum)
- Re-computes composite BJAI Score (spi = 0.40*ps + 0.35*cs + 0.25*es)
- Rolls baseYear & forecastYear forward automatically (2027F -> 2028F+)
"""
import datetime as dt
import json
import math
import os
import re
import time
import urllib.request

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "bjai_data.json")
UA = "BJAI-Autopilot/1.0 (+https://github.com)"


def fetch_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def holt_damped(series, alpha=0.5, beta=0.3, phi=0.85):
    vals = [float(x) for x in series if x is not None and x >= 0]
    if len(vals) < 3:
        last = vals[-1] if vals else 0.0
        return round(last), max(0, round(last * 0.8)), round(last * 1.2), 0.0
    level = vals[0]
    trend = vals[1] - vals[0]
    errs = []
    for y in vals[1:]:
        pred = level + phi * trend
        err = y - pred
        errs.append(err)
        # Mild Huber-style dampening for extreme 1-year spikes
        scale = max(10.0, 0.35 * max(level, 1.0))
        adj_err = max(-scale, min(scale, err))
        new_level = pred + alpha * adj_err
        new_trend = phi * trend + alpha * beta * adj_err
        level, trend = max(0.0, new_level), new_trend
    f_next = max(0.0, level + phi * trend)
    rmse = math.sqrt(sum(e * e for e in errs) / max(1, len(errs)))
    lo = max(0, round(f_next - 1.96 * rmse))
    hi = round(f_next + 1.96 * rmse)
    return round(f_next), lo, hi, round(rmse, 1)


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        pkg = json.load(f)

    now = dt.datetime.now(dt.timezone.utc)
    # Use completed year when running in Jan-Nov; current year in Dec
    base_year = now.year if now.month == 12 else now.year - 1
    years = list(range(base_year - 14, base_year + 1))
    journals = pkg["journals"]

    updated = 0
    for j in journals:
        oa = j.get("oa") or ""
        m = re.search(r"(S\d+)", oa)
        if not m:
            continue
        try:
            res = fetch_json(f"https://api.openalex.org/sources/{m.group(1)}")
            by_yr = {r["year"]: r["works_count"] for r in res.get("counts_by_year", [])}
            series = [int(by_yr.get(y, 0)) for y in years]
            if sum(1 for x in series if x > 0) < 4:
                continue
            al = float(j.get("al") or 0.5)
            be = float(j.get("be") or 0.3)
            f_next, lo, hi, rmse = holt_damped(series, alpha=min(0.85, max(0.15, al)), beta=min(0.7, max(0.05, be)), phi=0.85)
            last = max(1, series[-1])
            yoy = (f_next - last) / last * 100.0
            prev = max(1, series[-2])
            mom = (series[-1] - prev) / prev * 100.0
            # L2-calibrated logistic probability update
            logit = -0.35 + 0.045 * max(-40.0, min(60.0, yoy)) + 0.015 * max(-40.0, min(60.0, mom))
            prob = 1.0 / (1.0 + math.exp(-logit))
            es = round(max(0.0, min(100.0, prob * 100.0)), 1)

            ps = float(j.get("ps") or 50.0)
            cs = float(j.get("cs") or 50.0)
            spi = round(0.40 * ps + 0.35 * cs + 0.25 * es, 1)

            j["s"] = series
            j["f27"] = f_next
            j["lo"] = lo
            j["hi"] = hi
            j["rmse"] = rmse
            j["pr"] = round(prob, 4)
            j["es"] = es
            j["spi"] = spi
            if yoy >= 2.0:
                j["sig"] = "Expanding"
            elif yoy <= -8.0:
                j["sig"] = "Contracting"
            elif yoy < -2.0:
                j["sig"] = "Mean-Reverting"
            else:
                j["sig"] = "Stable"
            updated += 1
            time.sleep(0.05)
        except Exception as exc:
            print(f"[skip] {j.get('t')}: {exc}")

    # Re-rank descending by composite BJAI score
    journals.sort(key=lambda x: -(float(x.get("spi") or 0.0)))
    for idx, j in enumerate(journals, 1):
        j["r"] = idx

    pkg["lastUpdated"] = now.isoformat()
    pkg["baseYear"] = base_year
    pkg["forecastYear"] = base_year + 1
    pkg["years"] = years

    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(pkg, f, separators=(",", ":"))
    print(f"Updated {updated}/{len(journals)} journals -> forecast {base_year + 1}F")


if __name__ == "__main__":
    main()
