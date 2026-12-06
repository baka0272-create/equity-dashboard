#!/usr/bin/env python3
"""Watchlist 1D heatmap v2. Usage: heatmap_v2.py YYYY-MM-DD [prices.json] [out.png]
Default prices.json: data/<date>/prices.json. Sample/example tickers only."""
import sys, json, os, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm, colors, patches
from matplotlib.colorbar import ColorbarBase

date = sys.argv[1]
src = sys.argv[2] if len(sys.argv) > 2 else f"data/{date}/prices.json"
out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(src), "img-2-heatmap-v2.png")
NET = {"NVDA", "AMD", "AVGO", "AAPL", "MSFT", "GOOGL"}
ORDER = ["보유", "Core", "위성", "스윙", "Income", "테마관찰 전력·그리드", "테마관찰 네트워크·광"]
CAP = 5.0

for cand in ["Noto Sans CJK KR", "Noto Sans CJK JP", "NanumGothic", "Gothic A1"]:
    if any(cand == f.name for f in fm.fontManager.ttflist):
        plt.rcParams["font.family"] = cand; break
else:
    sys.exit("No Korean font found")
plt.rcParams["axes.unicode_minus"] = False

d = json.load(open(src))
rows = d["rows"]
ck = sorted(k for k in rows[0] if k.startswith("close_"))[-1]   # latest close key
label_date = d.get("session", "").split(" vs ")[0].replace("US ", "") or date
def grp(r):
    b = r["bucket"]
    if b == "테마관찰":
        return "테마관찰 네트워크·광" if r["ticker"] in NET else "테마관찰 전력·그리드"
    return b
groups = {g: [] for g in ORDER}
for r in rows:
    groups.setdefault(grp(r), []).append(r)
groups = {g: sorted(v, key=lambda r: -r["pct_1d"]) for g, v in groups.items() if v}

cmap = colors.LinearSegmentedColormap.from_list("rg", ["#b71c1c", "#e57373", "#3a3a3a", "#66bb6a", "#1b5e20"])
norm = colors.Normalize(-CAP, CAP)
COLS = 6; TW, TH, GAP, HH = 1.0, 0.62, 0.05, 0.36
# layout: two columns of groups
blocks = [(g, v, math.ceil(len(v) / COLS)) for g, v in groups.items()]
y = 0; pos = []
for g, v, nr in blocks:
    pos.append((g, v, y)); y += HH + nr * (TH + GAP) + 0.18
H = y
fig = plt.figure(figsize=(14, 1.9 + H * 1.55), dpi=100)
ax = fig.add_axes([0.02, 0.10, 0.96, 0.78 * (1)])
ax.set_xlim(0, COLS * (TW + GAP)); ax.set_ylim(H, 0); ax.axis("off")
fig.patch.set_facecolor("#1e1e1e")
for g, v, y0 in pos:
    avg = sum(r["pct_1d"] for r in v) / len(v)
    c = "#81c784" if avg > 0 else "#e57373" if avg < 0 else "#cccccc"
    ax.text(0.02, y0 + HH * 0.55, f"{g}  ({len(v)})", color="white", fontsize=13, fontweight="bold", va="center")
    ax.text(COLS * (TW + GAP) - 0.04, y0 + HH * 0.55, f"평균 {avg:+.2f}%", color=c, fontsize=12, fontweight="bold", va="center", ha="right")
    for i, r in enumerate(v):
        cx = (i % COLS) * (TW + GAP); cy = y0 + HH + (i // COLS) * (TH + GAP)
        p = r["pct_1d"]; flag = abs(p) >= 3
        ax.add_patch(patches.Rectangle((cx, cy), TW, TH, facecolor=cmap(norm(max(-CAP, min(CAP, p)))),
                     edgecolor="#ffeb3b" if flag else "#1e1e1e", lw=3.5 if flag else 1))
        ax.text(cx + TW / 2, cy + TH * 0.30, r["ticker"], color="white", fontsize=14, fontweight="bold", ha="center", va="center")
        ax.text(cx + TW / 2, cy + TH * 0.58, f"{p:+.2f}%", color="white", fontsize=12, ha="center", va="center")
        ax.text(cx + TW / 2, cy + TH * 0.82, f"${r[ck]:,.2f}", color="#e0e0e0", fontsize=9.5, ha="center", va="center")
up = [r for r in rows if r["pct_1d"] > 0]; dn = [r for r in rows if r["pct_1d"] < 0]
mx = max(rows, key=lambda r: r["pct_1d"]); mn = min(rows, key=lambda r: r["pct_1d"])
fig.text(0.02, 0.965, f"워치리스트 1D 히트맵 · {label_date} 종가", color="white", fontsize=19, fontweight="bold", va="top")
fig.text(0.02, 0.925, f"상승 {len(up)} · 하락 {len(dn)} · 보합 {len(rows)-len(up)-len(dn)}   |   최대 상승 {mx['ticker']} {mx['pct_1d']:+.2f}%   ·   최대 하락 {mn['ticker']} {mn['pct_1d']:+.2f}%   |   노란 테두리 = |1D| ≥ 3%",
         color="#dddddd", fontsize=11.5, va="top")
cax = fig.add_axes([0.30, 0.045, 0.40, 0.018])
cb = ColorbarBase(cax, cmap=cmap, norm=norm, orientation="horizontal", ticks=[-5, -2.5, 0, 2.5, 5])
cb.ax.set_xticklabels(["≤−5%", "−2.5%", "0", "+2.5%", "≥+5%"], color="white", fontsize=10)
cb.outline.set_edgecolor("#888")
fig.text(0.02, 0.012, f"출처: Yahoo Finance (v8 chart, 1D 종가 {d.get('session','')}). 매매 권유 아님. 수치로 생성, 화면 캡처 아님.", color="#aaaaaa", fontsize=9.5)
fig.savefig(out, facecolor=fig.get_facecolor())
print(out, fig.get_size_inches() * 100)
