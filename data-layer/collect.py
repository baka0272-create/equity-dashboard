#!/usr/bin/env python3
"""Collect briefing prices (usage: collect.py [YYYY-MM-DD]). Never print or write API keys / tokenized URLs."""
import json, os, time, math, urllib.request, urllib.parse, urllib.error, datetime, zoneinfo
from pathlib import Path

OUT = Path("data") / (__import__("sys").argv[1] if len(__import__("sys").argv)>1 else datetime.date.today().isoformat())
RAW = OUT / "raw"
RAW.mkdir(parents=True, exist_ok=True)

# keys from env only; never logged
FINNHUB = os.environ.get("FINNHUB_API_KEY", "")
FRED = os.environ.get("FRED_API_KEY", "")
ECOS = os.environ.get("ECOS_API_KEY", "")
TIINGO = os.environ.get("TIINGO_API_KEY", "")
ALPHAV = os.environ.get("ALPHAVANTAGE_API_KEY", "")

# EXAMPLE tickers only — replace with your own list. Not a recommendation.
HOLDINGS = ["AAPL", "MSFT", "KO", "JNJ", "XOM"]
BUCKETS = {
    "AAPL":"보유","MSFT":"보유","KO":"보유","JNJ":"보유","XOM":"보유",
    "JPM":"Core","UNH":"Core","PG":"Core",
    "HD":"위성","NKE":"위성",
    "NVDA":"스윙","AMD":"스윙","AVGO":"스윙","META":"스윙","AMZN":"스윙","GOOGL":"스윙",
    "VZ":"Income","T":"Income","PEP":"Income","MCD":"Income","WMT":"Income","PFE":"Income",
    "CAT":"테마관찰","DE":"테마관찰","BA":"테마관찰","HON":"테마관찰","LMT":"테마관찰","RTX":"테마관찰",
    "SO":"테마관찰","NEE":"테마관찰","DUK":"테마관찰","LIN":"테마관찰","ADP":"테마관찰","ACN":"테마관찰",
}
WATCH = list(BUCKETS.keys())
OTHERS = ["^DJI","^GSPC","^IXIC","^RUT","^VIX","^KS11","^KQ11","KRW=X","JPY=X","JPYKRW=X","DX-Y.NYB","CL=F","BZ=F","^TNX","^IRX","2YY=F"]
YF_ALL = WATCH + OTHERS
log = []

def slog(msg):
    log.append(msg)
    print(msg, flush=True)

def get_json(url, headers=None, timeout=25, attempts=3, sleep=1.5):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "Mozilla/5.0 EquityDesk/1.0"})
    last = None
    for i in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except Exception as e:
            last = e
            time.sleep(sleep * (i + 1))
    raise last

def save(name, obj):
    p = RAW / name
    with open(p, "w") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return p

# ---------- yfinance / Yahoo v8 ----------
slog("=== Yahoo v8 daily bars ===")
yf = {}
yf_fail = []
for s in YF_ALL:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?interval=1d&range=1mo"
    try:
        d = get_json(url)
        if not d.get("chart", {}).get("result"):
            raise ValueError(d.get("chart", {}).get("error") or "no result")
        r = d["chart"]["result"][0]
        ts = r.get("timestamp", []) or []
        q = r["indicators"]["quote"][0]
        tzname = r["meta"].get("exchangeTimezoneName") or "America/New_York"
        tz = zoneinfo.ZoneInfo(tzname)
        bars = []
        for t, c in zip(ts, q["close"]):
            if c is None:
                continue
            bars.append((datetime.datetime.fromtimestamp(t, tz).strftime("%Y-%m-%d"), float(c)))
        rmp = r["meta"].get("regularMarketPrice")
        rmt = r["meta"].get("regularMarketTime")
        rmt_iso = datetime.datetime.fromtimestamp(rmt, tz).isoformat() if rmt else None
        rec = {"bars": bars[-8:], "regularMarketPrice": rmp, "regularMarketTime": rmt_iso, "tz": tzname}
        yf[s] = rec
        # save compact bars only, not full yahoo payload (large)
        save(f"yf_{s.replace('^','_').replace('=','_')}.json", rec)
        last = bars[-3:] if bars else []
        slog(f"  {s}: last={last} rmp={rmp} {rmt_iso}")
    except Exception as e:
        yf_fail.append(s)
        yf[s] = {"error": type(e).__name__ + ": " + str(e)[:200]}
        slog(f"  FAIL {s}: {type(e).__name__}")
    time.sleep(0.15)

save("yf_summary.json", yf)

# ---------- Finnhub quotes (holdings + a few others as backup) ----------
slog("=== Finnhub quotes (holdings) ===")
fh = {}
if not FINNHUB:
    slog("  SKIP: FINNHUB_API_KEY missing")
else:
    for s in HOLDINGS + ["HD", "NKE"]:
        try:
            url = f"https://finnhub.io/api/v1/quote?symbol={s}&token={FINNHUB}"
            d = get_json(url)
            # response should not include the token
            rec = {k: d.get(k) for k in ("c", "d", "dp", "h", "l", "o", "pc", "t")}
            if rec.get("t"):
                rec["t_iso"] = datetime.datetime.fromtimestamp(rec["t"], zoneinfo.ZoneInfo("America/New_York")).isoformat()
            fh[s] = rec
            slog(f"  {s}: c={rec.get('c')} pc={rec.get('pc')} dp={rec.get('dp')} t={rec.get('t_iso')}")
        except Exception as e:
            fh[s] = {"error": type(e).__name__}
            slog(f"  FAIL {s}: {type(e).__name__}")
        time.sleep(0.2)
save("finnhub_quotes.json", fh)

# ---------- Tiingo EOD (holdings) ----------
slog("=== Tiingo EOD (holdings) ===")
ti = {}
if not TIINGO:
    slog("  SKIP: TIINGO_API_KEY missing")
else:
    headers = {"Authorization": f"Token {TIINGO}", "User-Agent": "EquityDesk/1.0", "Content-Type": "application/json"}
    for s in HOLDINGS:
        try:
            url = f"https://api.tiingo.com/tiingo/daily/{s.lower()}/prices?startDate=2026-10-20"
            d = get_json(url, headers=headers)
            # keep date, adjClose, close, volume only
            slim = []
            for row in d[-8:]:
                slim.append({k: row.get(k) for k in ("date", "close", "adjClose", "volume")})
            ti[s] = slim
            slog(f"  {s}: last={slim[-3:] if slim else []}")
        except Exception as e:
            ti[s] = {"error": type(e).__name__ + ": " + str(e)[:200]}
            slog(f"  FAIL {s}: {type(e).__name__}")
        time.sleep(0.2)
save("tiingo_eod.json", ti)

# ---------- FRED DGS10 / DGS2 ----------
slog("=== FRED DGS10 / DGS2 ===")
fred_out = {}
if not FRED:
    slog("  SKIP: FRED_API_KEY missing")
else:
    for sid in ("DGS10", "DGS2"):
        try:
            url = f"https://api.stlouisfed.org/fred/series/observations?series_id={sid}&api_key={FRED}&file_type=json&sort_order=desc&limit=12"
            d = get_json(url)
            obs = [{"date": o["date"], "value": o["value"]} for o in d.get("observations", [])]
            # drop leading missing
            fred_out[sid] = obs
            valid = [o for o in obs if o["value"] not in (".", "", None)]
            slog(f"  {sid}: latest valid={valid[0] if valid else None}")
        except Exception as e:
            fred_out[sid] = {"error": type(e).__name__}
            slog(f"  FAIL {sid}: {type(e).__name__}")
        time.sleep(0.2)
save("fred_dgs.json", fred_out)

# ---------- ECOS USD/KRW ----------
slog("=== ECOS USD/KRW ===")
ecos_out = {}
if not ECOS:
    slog("  SKIP: ECOS_API_KEY missing")
else:
    try:
        url = f"https://ecos.bok.or.kr/api/StatisticSearch/{ECOS}/json/kr/1/15/731Y001/D/20261020/20261111/0000001"
        d = get_json(url)
        # typical structure StatisticSearch.row
        rows = (d.get("StatisticSearch") or {}).get("row") or d.get("row") or []
        slim = [{"date": r.get("TIME"), "value": r.get("DATA_VALUE"), "item": r.get("ITEM_NAME1")} for r in rows]
        ecos_out = {"rows": slim, "count": len(slim)}
        slog(f"  ECOS rows={len(slim)} last={slim[-3:] if slim else []}")
    except Exception as e:
        ecos_out = {"error": type(e).__name__ + ": " + str(e)[:200]}
        slog(f"  FAIL ECOS: {type(e).__name__}")
save("ecos_usdkrw.json", ecos_out)

# ---------- Cross-check holdings ----------
slog("=== Holdings cross-check ===")
conflicts = []
checks = {}

def yf_close_on(sym, date):
    rec = yf.get(sym) or {}
    for d, c in rec.get("bars") or []:
        if d == date:
            return c
    return None

def last_two_yf(sym):
    bars = (yf.get(sym) or {}).get("bars") or []
    if len(bars) < 2:
        return None
    return bars[-1], bars[-2]

TARGET = ""  # use last two bars
PRIOR = ""

for s in HOLDINGS:
    y_last = last_two_yf(s)
    y_c = y_p = y_d = y_pd = None
    if y_last:
        (y_d, y_c), (y_pd, y_p) = y_last
    # prefer exact TARGET date if present
    bars = (yf.get(sym) or {}).get("bars") if False else (yf.get(s) or {}).get("bars") or []
    byd = {d: c for d, c in bars}
    if TARGET in byd and PRIOR in byd:
        y_d, y_c, y_pd, y_p = TARGET, byd[TARGET], PRIOR, byd[PRIOR]

    fh_c = (fh.get(s) or {}).get("c")
    fh_pc = (fh.get(s) or {}).get("pc")
    fh_dp = (fh.get(s) or {}).get("dp")

    ti_rows = ti.get(s) if isinstance(ti.get(s), list) else []
    ti_by = {}
    for r in ti_rows:
        dt = (r.get("date") or "")[:10]
        if dt:
            ti_by[dt] = r.get("adjClose") if r.get("adjClose") is not None else r.get("close")
    ti_c = ti_by.get(TARGET) or (ti_rows[-1].get("adjClose") if ti_rows else None)
    ti_d = TARGET if TARGET in ti_by else ((ti_rows[-1].get("date") or "")[:10] if ti_rows else None)
    ti_p = ti_by.get(PRIOR)
    if ti_p is None and len(ti_rows) >= 2:
        ti_p = ti_rows[-2].get("adjClose") if ti_rows[-2].get("adjClose") is not None else ti_rows[-2].get("close")

    def r2(x):
        return None if x is None else round(float(x), 4)

    rec = {
        "yfinance": {"date": y_d, "close": r2(y_c), "prior_date": y_pd, "prior": r2(y_p)},
        "finnhub": {"c": r2(fh_c), "pc": r2(fh_pc), "dp": r2(fh_dp)},
        "tiingo": {"date": ti_d, "close": r2(ti_c), "prior": r2(ti_p)},
    }
    # compare closes on TARGET (or last) within 0.5% or $0.05
    vals = []
    if y_c is not None:
        vals.append(("yfinance", float(y_c)))
    if fh_c is not None:
        vals.append(("finnhub", float(fh_c)))
    if ti_c is not None:
        vals.append(("tiingo", float(ti_c)))
    rec["values"] = vals
    if len(vals) >= 2:
        base = vals[0][1]
        for name, v in vals[1:]:
            if base == 0:
                continue
            rel = abs(v - base) / abs(base)
            absd = abs(v - base)
            if rel > 0.005 and absd > 0.05:
                conflicts.append({"ticker": s, "a": vals[0], "b": (name, v), "rel_pct": round(rel*100, 3)})
    rec["conflict"] = any(c["ticker"]==s for c in conflicts)
    checks[s] = rec
    slog(f"  {s}: yf={rec['yfinance']} fh={rec['finnhub']} ti={rec['tiingo']} conflict={rec['conflict']}")

save("holdings_crosscheck.json", {"checks": checks, "conflicts": conflicts})
save("collect_log.json", {"fail_yf": yf_fail, "notes": log})
slog("DONE collect")
print("CONFLICTS", json.dumps(conflicts, ensure_ascii=False))
print("YF_FAIL", yf_fail)
