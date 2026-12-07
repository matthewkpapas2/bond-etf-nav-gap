"""Parse the 'Historical' sheet (daily NAV, shares outstanding) from iShares fund
data files (the .xls from each fund page's "Data Download" link; it is SpreadsheetML XML).
Usage: python parse_ishares_nav.py raw/  -> data/ishares_nav.csv
Expects raw/LQD.xls, raw/HYG.xls, raw/AGG.xls, raw/TLT.xls"""
import re, sys, pandas as pd
raw_dir = sys.argv[1] if len(sys.argv) > 1 else "raw"
out = []
for t in ["LQD", "HYG", "AGG", "TLT"]:
    xml = open(f"{raw_dir}/{t}.xls", encoding="utf-8-sig", errors="ignore").read()
    sheet = re.search(r'<ss:Worksheet ss:Name="Historical">(.*?)</ss:Worksheet>', xml, re.S).group(1)
    rows = [[re.sub(r"<.*?>", "", c).strip() for c in re.findall(r"<ss:Data[^>]*>(.*?)</ss:Data>", r, re.S)]
            for r in re.findall(r"<ss:Row>(.*?)</ss:Row>", sheet, re.S)]
    df = pd.DataFrame(rows[1:], columns=rows[0])
    out.append(pd.DataFrame({
        "date": pd.to_datetime(df["As Of"], format="%b %d, %Y"),
        "ticker": t,
        "nav": pd.to_numeric(df["NAV per Share"], errors="coerce"),
        "shares_out": pd.to_numeric(df["Shares Outstanding"], errors="coerce"),
    }))
pd.concat(out).sort_values(["ticker", "date"]).to_csv("data/ishares_nav.csv", index=False)
print("wrote data/ishares_nav.csv")
