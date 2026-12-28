"""Verify the released aggregates and draw a corrected figure from the XLSX tables.

Run with Python 3.10+ and openpyxl. No individual data or network required.
"""
from __future__ import annotations

import argparse
from html import escape
import json
import math
from pathlib import Path

from openpyxl import load_workbook


def rows(base, stem):
    book = load_workbook(base / "tables" / (stem + ".xlsx"), read_only=True, data_only=True)
    try:
        sheet = book.worksheets[0]
        header, *data = sheet.iter_rows(min_row=6, min_col=2, values_only=True)
        return [dict(zip(header, row, strict=True)) for row in data]
    finally:
        book.close()


def interval_chart(data):
    """Render in the workbook's original row order. The old PNG reverses the labels."""
    result = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="610" viewBox="0 0 1080 610" role="img" aria-labelledby="title desc">',
              '<title id="title">Paired differences in correlation with prize money</title>',
              '<desc id="desc">Only the men’s Kendall interval crosses zero. Both Spearman intervals by sex lie below zero, favoring WTT.</desc>',
              '<rect width="1080" height="610" fill="white"/>',
              '<g font-family="Arial, Helvetica, sans-serif" fill="#15334e">']

    def text(x, y, value, size=19, bold=False, anchor="start", color="#15334e"):
        weight = 700 if bold else 400
        result.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{color}">{escape(value)}</text>')

    def x(v):
        return round(255 + (v + 0.4) * 1000, 3)

    def num(v):
        return f"{v:.3f}".replace("-", "−")

    text(30, 42, "Which ranking follows prize money more closely?", 30, True)
    text(30, 77, "TTS minus WTT correlation   /   10,000 paired resamples per group", 20)
    text(30, 128, "Group", 17, True)
    text(120, 128, "Measure", 17, True)
    text(255, 128, "Higher WTT correlation", 17, True, color="#18699A")
    text(825, 128, "Mean", 17, True, "end")
    text(950, 128, "95% interval", 17, True, "middle")
    for i in [0, 1, 2]:
        result.append(f'<rect x="18" y="{144+112*i}" width="1044" height="108" fill="{["#F2F6F9","#EAF3FA","#F2F6F9"][i]}"/>')
    for v in [-.4, -.3, -.2, -.1, 0, .1]:
        c = "#183248" if v == 0 else "#D1DDE7"
        result.append(f'<path d="M{x(v)} 144v332" stroke="{c}" stroke-width="{2 if v==0 else 1}"/>')
        text(x(v), 501, f"{v:.1f}".replace("-", "−"), 16, anchor="middle")
    for i, r in enumerate(data):
        y = 171 + i * 56
        lo, high, mean = r["95% lower"], r["95% upper"], r["Mean gap"]
        c = "#A44D18" if lo <= 0 <= high else "#146694"
        text(30, y+6, r["Group"] if i % 2 == 0 else "", 18, True)
        text(120, y+6, r["Measure"], 18)
        result.append(f'<path d="M{x(lo)} {y}H{x(high)}" stroke="{c}" stroke-linecap="round" stroke-width="5"/>')
        result.append(f'<circle cx="{x(mean)}" cy="{y}" r="7" fill="{c}" stroke="white" stroke-width="1.5"/>')
        text(825, y+6, num(mean), 18, True, "end", c)
        text(950, y+6, f"[{num(lo)}, {num(high)}]", 18, False, "middle", c)
    text(30, 552, "Only the men’s Kendall interval crosses zero. The direction of this difference is uncertain.", 20, True)
    text(30, 585, "Figure 12 revised with the row labels and scale from the bootstrap table.", 17, color="#456278")
    result.append("</g></svg>")
    return "\n".join(result) + "\n"


def check(valid, explanation):
    if not valid:
        raise ValueError(explanation)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for the summary and corrected SVG")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    corr = rows(args.root, "correlations")
    cv = rows(args.root, "cross-validation")
    count = rows(args.root, "rank-deviation")
    boot = rows(args.root, "bootstrap")
    check([len(z) for z in [corr, cv, count, boot]] == [18, 6, 3, 6], "Unexpected table dimensions")
    check([(r["Group"],r["Measure"]) for r in boot] == [(g, m) for g in ["Pooled","Men","Women"] for m in ["Spearman","Kendall"]], "Unexpected order")
    check([r["Group"] for r in count]==["Men","Women","Pooled"], "Unexpected group order")
    output = {}
    for group, expected in zip(["Pooled", "Men", "Women"], [62, 33, 29]):
        n = next(r for r in count if r["Group"] == group)
        check(n["Athletes"] == expected == sum(n[c] for c in ["WTT closer","TTS closer","Equal gaps"]), "Count mismatch")
        v = {r["System"]: r for r in cv if r["Group"] == group}
        c = {(r["System"], r["Measure"].split()[0]): r["Coefficient"] for r in corr if r["Group"] == group}
        check(len(c) == 6 and all(-1 <= x <= 1 for x in c.values()), "Correlations invalid")
        check(v["WTT"]["Mean RMSE"] < v["TTS"]["Mean RMSE"], "Check error direction")
        check(all(r["Folds"]==5 and r["Repeats"]==10 for r in v.values()), "Check split settings")
        check(v["WTT"]["Seed"] == v["TTS"]["Seed"], "Different folds")
        check(all(r["N"]==expected for r in corr if r["Group"]==group), "Sample sizes differ")
        output[group] = {"rank_gaps":n, "correlations":{}, "cv":v}
        for b in (r for r in boot if r["Group"]==group):
            method = b["Measure"]
            low, mean, high = b["95% lower"], b["Mean gap"], b["95% upper"]
            check(low<=mean<=high and b["Draws"]==10000, "Check paired draws")
            uncertain = (group,method)==("Men","Kendall")
            check((low<=0<=high) if uncertain else high<0, "Unexpected interval direction")
            tts, wtt = c["TTS",method], c["WTT",method]
            check(wtt > tts, "Check coefficient order")
            output[group]["correlations"][method] = {"WTT":wtt,"TTS":tts,"observed_tts_minus_wtt":tts-wtt,"bootstrap":b}
    for key in ["WTT closer","TTS closer","Equal gaps","Athletes"]:
        check(count[0][key]+count[1][key]==count[2][key], "Invalid total")
    for col in ["WTT mean gap", "TTS mean gap"]:
        weighted = sum(r["Athletes"]*r[col] for r in count[:2])/62
        check(math.isclose(weighted,count[2][col]), "Invalid pooled mean")
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"results.json").write_text(json.dumps(output, indent=2, ensure_ascii=False)+"\n",encoding="utf-8")
    (args.output/"12-bootstrap-corrected.svg").write_text(interval_chart(boot), encoding="utf-8")
    print("Checked four aggregate tables. Saved results.json and 12-bootstrap-corrected.svg.")


if __name__ == "__main__":
    main()
