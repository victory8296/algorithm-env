"""Aggregate seed medians and write two self-contained SVG figures."""
import argparse
import csv
import math
import statistics
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

from benchmark import write_csv
from search import METHODS

COLORS = {"Naive": "#a84a12", "KMP": "#007d73", "RK": "#4d57a7"}


def summarize(folder):
    groups = defaultdict(list)
    with (folder / "cases.csv").open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            groups[int(row["n"]), int(row["m"]), row["mode"], row["method"]].append(row)
    summary = []
    for (n, m, mode, name), rows in groups.items():
        times = [float(r["median_ms"]) for r in rows]
        summary.append(dict(n=n, m=m, mode=mode, method=name, seeds=len(rows),
                            median_ms=statistics.median(times), min_ms=min(times), max_ms=max(times),
                            median_comparisons=statistics.median(int(r["comparisons"]) for r in rows),
                            median_hash_checks=statistics.median(int(r["hash_checks"]) for r in rows),
                            total_collisions=sum(int(r["collisions"]) for r in rows)))
    write_csv(folder / "summary.csv", summary)
    return summary


def chart(rows, folder, mode, field, filename):
    largest = max(row["n"] for row in rows)
    rows = [r for r in rows if r["mode"] == mode and r["n"] == largest]
    draw(rows, "m", field, folder / filename, "Pattern length m")


def random_figure(rows, folder):
    pattern_length = 16
    data = [r for r in rows if r["mode"] == "absent_unforced" and r["m"] == pattern_length]
    draw(data, "n", "median_ms", folder / "random-time.svg", "Text length n")


def draw(data, axis, field, path, xlabel):
    xs = sorted({r[axis] for r in data})
    methods = [a for a in METHODS if any(r["method"] == a and r[field] > 0 for r in data)]
    values = [r[field] for r in data if r[field] > 0]
    low, high = math.floor(math.log10(min(values))), math.ceil(math.log10(max(values)))
    high = max(high, low + 1)
    def xpos(val):
        return 86 + 492 * xs.index(val) / max(1, len(xs)-1)
    def ypos(val):
        return 180 - 145 * (math.log10(val)-low) / (high-low)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 650 230">',
           '<rect width="650" height="230" fill="white"/>',
           '<g font-family="Arial,sans-serif" font-size="14" fill="#273b44">']
    def label(x,y,s,anchor="middle"):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}">{escape(str(s))}</text>')
    label(10,17,"Time (ms, log scale)" if field=="median_ms" else "Comparisons (log scale)","start")
    for exponent in range(low,high+1):
        value = 10**exponent
        y = ypos(value)
        svg.append(f'<path d="M75 {y} H590" stroke="#d9e1e4"/>')
        label(68,y+5,f"{value:g}","end")
    for x in xs:
        label(xpos(x),202,f"{x:,}")
    label(332,224,xlabel)
    for i, name in enumerate(methods):
        series = sorted((r for r in data if r["method"]==name),key=lambda r:r[axis])
        coords = [(xpos(r[axis]), ypos(r[field])) for r in series]
        color = COLORS[name]
        points = " ".join(f"{x},{y}" for x,y in coords)
        svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.8"/>')
        for x,y in coords:
            svg.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')
        x = 375 + 78*i
        svg.append(f'<path d="M{x} 12 h17" stroke="{color}" stroke-width="3"/>')
        label(x+21,17,name,"start")
    svg.append('</g></svg>')
    path.write_text("\n".join(svg), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    rows = summarize(args.folder)
    random_figure(rows, args.folder)
    chart(rows, args.folder, "repeat", "median_ms", "repeat-time.svg")
    chart(rows, args.folder, "repeat", "median_comparisons", "repeat-count.svg")
    print(f"{len(rows)} condition/algorithm summaries and 3 SVG figures written.")
