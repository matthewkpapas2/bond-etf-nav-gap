"""Builds index.html from data/results.json and data/lqd_2020_chart.csv. Run from the folder above code/."""
import json, pandas as pd, html
R = json.load(open("data/results.json")); F = R["funds"]
c = pd.read_csv("data/lqd_2020_chart.csv", parse_dates=["date"])

# ---------- chart geometry ----------
W, L, Rm = 720, 46, 12
top_y0, top_h = 14, 118          # price vs NAV panel
bot_y0, bot_h = 162, 96         # gap panel
n = len(c); xw = (W - L - Rm) / (n - 1)
X = lambda i: L + i * xw
pmin, pmax = 98, 136
YP = lambda v: top_y0 + (pmax - v) / (pmax - pmin) * top_h
gmin, gmax = -550, 550
YG = lambda v: bot_y0 + (gmax - v) / (gmax - gmin) * bot_h

def path(vals, f):
    return "M" + " L".join(f"{X(i):.1f},{f(v):.1f}" for i, v in enumerate(vals))

s = []
# top panel grid + labels
for v in [100, 110, 120, 130]:
    s.append(f'<line class="grid" x1="{L}" x2="{W-Rm}" y1="{YP(v):.1f}" y2="{YP(v):.1f}"/><text class="ax" x="{L-6}" y="{YP(v)+3.5:.1f}" text-anchor="end">${v}</text>')
# Fed line
fed_i = int(c.index[c.date == "2020-03-23"][0]); hy_i = int(c.index[c.date == "2020-04-09"][0])
for i, lab, dy in [(fed_i, "Mar 23: Fed says it will buy IG bond ETFs", 9), (hy_i, "Apr 9: adds high-yield", 0)]:
    s.append(f'<line class="evt" x1="{X(i):.1f}" x2="{X(i):.1f}" y1="{top_y0}" y2="{bot_y0+bot_h}"/>')
    yy = top_y0 + 9 if dy else top_y0 + top_h - 4
    s.append(f'<text class="ann" x="{X(i)+4:.1f}" y="{yy}">{lab}</text>')
s.append(f'<path class="nav" d="{path(c.nav, YP)}"/>')
s.append(f'<path class="px" d="{path(c.close, YP)}"/>')
# direct labels
li = int(c.index[c.date == "2020-03-19"][0])
s.append(f'<text class="lab" x="{X(li)-6:.1f}" y="{YP(c.close[li])+14:.1f}" text-anchor="end">ETF price</text>')
s.append(f'<text class="lab" x="{X(li)+6:.1f}" y="{YP(c.nav[li])-8:.1f}">NAV</text>')
s.append(f'<text class="ttl" x="{L}" y="{top_y0-3}">LQD closing price vs official NAV, per share</text>')
# bottom panel
s.append(f'<text class="ttl" x="{L}" y="{bot_y0-7}">Gap = price / NAV − 1, in basis points</text>')
for v in [-500, -250, 0, 250, 500]:
    cls = "zero" if v == 0 else "grid"
    s.append(f'<line class="{cls}" x1="{L}" x2="{W-Rm}" y1="{YG(v):.1f}" y2="{YG(v):.1f}"/><text class="ax" x="{L-6}" y="{YG(v)+3.5:.1f}" text-anchor="end">{v:+d}</text>'.replace("+0", "0"))
bw = max(xw - 2, 1.5)
for i, v in enumerate(c.prem_bp):
    y0, y1 = sorted([YG(0), YG(v)])
    s.append(f'<rect class="gap" x="{X(i)-bw/2:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{max(y1-y0,0.5):.1f}" rx="1"/>')
s.append(f'<path class="adj" d="{path(c.adj_bp, YG)}"/>')
s.append(f'<text class="lab2" x="{X(li)+6:.1f}" y="{YG(c.prem_bp[li])+10:.1f}">raw gap −508</text>')
ai = int(c.index[c.date == "2020-03-26"][0])
s.append(f'<text class="lab2 adjl" x="{X(ai)+6:.1f}" y="{YG(-150):.1f}">gap left after the lag model</text>')
# x axis
for dstr, lab in [("2020-02-14", "Feb 14"), ("2020-03-02", "Mar 2"), ("2020-03-16", "Mar 16"), ("2020-04-01", "Apr 1"), ("2020-04-15", "Apr 15"), ("2020-04-30", "Apr 30")]:
    i = int(c.index[c.date == dstr][0])
    s.append(f'<text class="ax" x="{X(i):.1f}" y="{bot_y0+bot_h+14}" text-anchor="middle">{lab}</text>')
# hover
s.append(f'<line id="xh" class="xh" x1="0" x2="0" y1="{top_y0}" y2="{bot_y0+bot_h}" visibility="hidden"/>')
s.append(f'<rect id="hit" x="{L}" y="{top_y0}" width="{W-L-Rm}" height="{bot_y0+bot_h-top_y0}" fill="transparent"/>')
H = bot_y0 + bot_h + 20
svg = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="LQD price versus NAV and the gap between them, February to April 2020">' + "".join(s) + "</svg>"
pts = [[d.strftime("%b %-d"), float(p), float(nv), round(float(g)), round(float(a))] for d, p, nv, g, a in zip(c.date, c.close, c.nav, c.prem_bp, c.adj_bp)]

L_ = F["LQD"]; H_ = F["HYG"]
so = L_["shares_out_2020"]; created = so["2020-04-30"] - so["2020-03-23"]
created_bn = created * L_["nav_2020-04-30"] / 1e9
seg = c.set_index("date").loc["2020-03-23":"2020-04-30", "prem_bp"]
prem_days, all_days = int((seg > 0).sum()), len(seg)

def row(t):
    f = F[t]; y = f["mean_abs_prem_by_year"]
    return (f"<tr><td><b>{t}</b></td><td>{y['2019']:.0f}</td><td>{y['2026']:.0f}</td>"
            f"<td>{f['nav_response_other_years'][0]*100:.0f}%</td><td><b>{f['nav_response_2020'][0]*100:.0f}%</b></td>"
            f"<td>{f['big_gap_days']}</td><td>{f['big_gap_5d_nav_toward_bp']:+d}</td><td>{f['big_gap_5d_px_toward_bp']:+d}</td>"
            f"<td>{f['big_gap_left_after_5d_bp']}</td></tr>").replace("-", "\u2212")
names = {"LQD": "investment-grade corporates", "HYG": "high-yield corporates", "AGG": "total US bond market", "TLT": "20+ year Treasuries"}

import base64
def ff(fam, file, w, style="normal"):
    b = base64.b64encode(open(f"code/fonts/{file}", "rb").read()).decode()
    return f'@font-face{{font-family:"{fam}";src:url(data:font/woff2;base64,{b}) format("woff2");font-weight:{w};font-style:{style};font-display:swap}}'
FONTS = "".join([ff("Source Serif 4", "source-serif-4-latin-400-normal.woff2", 400), ff("Source Serif 4", "source-serif-4-latin-400-italic.woff2", 400, "italic"),
                 ff("Source Serif 4", "source-serif-4-latin-600-normal.woff2", 600), ff("Source Serif 4", "source-serif-4-latin-700-normal.woff2", 700),
                 ff("IBM Plex Mono", "ibm-plex-mono-latin-400-normal.woff2", 400), ff("IBM Plex Mono", "ibm-plex-mono-latin-500-normal.woff2", 500)])
tpl = open("code/page_template.html").read().replace("{{FONTS}}", FONTS)
out = (tpl.replace("{{SVG}}", svg).replace("{{PTS}}", json.dumps(pts))
          .replace("{{ROWS}}", "".join(row(t) for t in ["LQD", "HYG", "AGG", "TLT"])))
for k, v in {
    "LQD_MIN": L_["min_prem"][1], "LQD_MAX": L_["max_prem"][1],
    "BIG_N": L_["big_gap_days"], "BIG_AVG": L_["big_gap_avg_bp"], "BIG_NAV": L_["big_gap_5d_nav_toward_bp"],
    "BIG_PX": abs(L_["big_gap_5d_px_toward_bp"]), "BIG_LEFT": L_["big_gap_left_after_5d_bp"],
    "R20": round(L_["nav_response_2020"][0]*100), "ROTH": round(L_["nav_response_other_years"][0]*100),
    "R20_LAG": round((L_["nav_response_2020"][1] + L_["nav_response_2020"][2])*100),
    "HYG_R": round(H_["nav_response_other_years"][0]*100),
    "HOL_A": L_["holiday_mean_abs_prem_2018_2023"], "HOL_B": L_["holiday_mean_abs_prem_2024_2026"],
    "HOL_NAV": L_["holiday_mean_abs_navret_2018_2023"], "NORM": round(L_["normal_day_mean_abs_prem"]),
    "TLT_HOL_A": F["TLT"]["holiday_mean_abs_prem_2018_2023"], "TLT_HOL_B": F["TLT"]["holiday_mean_abs_prem_2024_2026"],
    "ADJ_RAW": L_["mar_apr_2020_mean_abs_raw"], "ADJ_NEW": L_["mar_apr_2020_mean_abs_adjusted"],
    "HADJ_RAW": H_["mar_apr_2020_mean_abs_raw"], "HADJ_NEW": H_["mar_apr_2020_mean_abs_adjusted"],
    "B1": f"{L_['lag_model_coefs'][1]:.2f}", "B2": f"{L_['lag_model_coefs'][2]:.2f}",
    "CREATED_M": round(created/1e6), "CREATED_BN": f"{created_bn:.1f}",
    "DAYS": f"{R['days_per_fund']:,}", "PD": prem_days, "AD": all_days,
}.items():
    out = out.replace("{{" + k + "}}", str(v).replace("-", "\u2212") if isinstance(v, int) else str(v))
assert "{{" not in out, out[out.index("{{"):out.index("{{")+40]
open("index.html", "w").write(out)
print("wrote index.html")
