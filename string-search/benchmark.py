"""Run from the project directory. Standard library only."""
import argparse
import csv
from itertools import product
from pathlib import Path
import platform
import random
import statistics
import time

from search import METHODS, rabin_karp

SIZES = (1000, 10000, 100000)
LENGTHS = (4, 16, 64, 256)
MODES = ("absent_unforced", "middle", "end", "repeat")


def make_case(n, m, seed, mode):
    if mode == "repeat":
        return "A" * n, "A" * (m - 1) + "B"
    rng = random.Random(seed)
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    text = "".join(rng.choices(alphabet, k=n))
    pattern = "".join(rng.choices(alphabet, k=m))
    if mode in ("middle", "end"):
        start = n // 2 if mode == "middle" else n - m
        text = text[:start] + pattern + text[start + m:]
    return text, pattern


class CountedChar(str):
    """Used only during the separate operation-count run."""
    comparisons = 0

    def __eq__(self, other):
        CountedChar.comparisons += 1
        return str.__eq__(self, other)

    def __ne__(self, other):
        CountedChar.comparisons += 1
        return str.__ne__(self, other)


def counted(method, text, pattern):
    # Reuse counted character objects so long repeated strings stay inexpensive.
    symbols = {c: CountedChar(c) for c in set(text + pattern)}
    t = [symbols[c] for c in text]
    p = [symbols[c] for c in pattern]
    CountedChar.comparisons = 0
    collisions = [0]
    if method is rabin_karp:
        index = method(t, p, collisions=collisions)
        # One window-hash equality per visited start, including the matching start.
        windows = (0 if not p or len(p) > len(t) else
                   index + 1 if index >= 0 else len(t) - len(p) + 1)
    else:
        index = method(t, p)
        windows = 0
    return index, CountedChar.comparisons, windows, collisions[0]


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(out, quick):
    out.mkdir(parents=True, exist_ok=True)
    sizes = SIZES[:1] if quick else SIZES
    lengths = LENGTHS[:2] if quick else LENGTHS
    measured = 2 if quick else 10
    order_rng = random.Random(718)
    raw, summary = [], []
    for n, m, mode in product(sizes, lengths, MODES):
        for seed in ([0] if quick or mode == "repeat" else range(5)):
            text, pattern = make_case(n, m, seed, mode)
            expected = text.find(pattern)
            counts = {}
            times = {name: [] for name in METHODS}
            for name, method in METHODS.items():
                counts[name] = counted(method, text, pattern)
                if counts[name][0] != expected or method(text, pattern) != expected:
                    raise AssertionError((name, n, m, mode, seed))
            for turn in range(3 + measured):
                names = list(METHODS)
                order_rng.shuffle(names)
                for place, name in enumerate(names, 1):
                    method = METHODS[name]
                    start = time.perf_counter_ns()
                    index = method(text, pattern)
                    elapsed = time.perf_counter_ns() - start
                    if index != expected:
                        raise AssertionError((name, index, expected))
                    if turn >= 3:
                        times[name].append(elapsed)
                        raw.append(dict(n=n, m=m, mode=mode, seed=seed, method=name,
                                        trial=turn-2, order=place, time_ns=elapsed))
            for name in METHODS:
                index, comparisons, hashes, collisions = counts[name]
                summary.append(dict(n=n, m=m, mode=mode, seed=seed, method=name,
                                    index=index, comparisons=comparisons, hash_checks=hashes,
                                    collisions=collisions, median_ms=statistics.median(times[name])/1e6))
        print(f"verified n={n:6} m={m:3} mode={mode}", flush=True)
    write_csv(out / "trials.csv", raw)
    write_csv(out / "cases.csv", summary)
    env = f"{platform.python_implementation()} {platform.python_version()} | {platform.system()} {platform.release()} | {platform.machine()}"
    (out / "environment.txt").write_text(env + "\n", encoding="utf-8")
    print(f"{len(summary)//3} inputs | {len(summary)} algorithm checks | {len(raw)} timed searches")
    print(env)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--out", type=Path, default=Path("run"))
    args = parser.parse_args()
    run(args.out, args.quick)
