#!/usr/bin/env python3
"""Generate the SVG charts embedded in the exam_v4 blog post.

Output lands in static/images/exam-v4/ and is committed, so the post renders
without a build step. Re-run after changing any number below; the data here is
transcribed from docs/reports/EXAM_V3_2026-08-07_R9700.md and
docs/reports/EXAM_V4_2026-08-09_TB21.md and
docs/reports/EXAM_V4_2026-08-12_MUSE_GLIMMER.md.

Palette is validated against the site's dark surface (#181818) with the dataviz
skill's validator: categorical #3d8fc8 / #c08417, ordinal blue ramp
#2a6b96 -> #3d8fc8 -> #7cc0ea. Do not swap colours without re-running it.
"""

from pathlib import Path

OUT = Path(__file__).resolve().parents[3] / "static" / "images" / "exam-v4"

FG = "#d8d8d8"       # primary ink
MUTED = "#a8a8a8"    # secondary ink
GRID = "#3a3a3a"
BLUE = "#3d8fc8"     # categorical 1 / single series
AMBER = "#c08417"    # categorical 2
TIER = {"easy": "#2a6b96", "medium": "#3d8fc8", "hard": "#7cc0ea"}
SURFACE = "#181818"  # only used for the 2px separation ring between marks

FONT = ('font-family="-apple-system,BlinkMacSystemFont,\'Segoe UI\','
        'Roboto,Helvetica,Arial,sans-serif"')

W = 760
PAD_L = 208
PAD_R = 40


def svg(height, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" '
        f'width="100%" style="max-width:{W}px;height:auto" role="img" '
        f'aria-label="{title}" {FONT}>\n'
        f'<title>{title}</title>\n{body}</svg>\n'
    )


def text(x, y, s, size=13, fill=FG, anchor="start", weight="400", opacity=1.0):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}" '
            f'opacity="{opacity}">{s}</text>\n')


def bar(x, y, w, h, fill, r=4, round_left=False, round_right=True):
    """Bar with rounded data-end only; the baseline end stays square."""
    w = max(w, 0.0)
    r = min(r, w / 2, h / 2)
    if r <= 0:
        return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" fill="{fill}"/>\n'
    rl, rr = (r if round_left else 0), (r if round_right else 0)
    d = (f'M{x + rl:.1f},{y} H{x + w - rr:.1f} '
         f'{f"a{rr},{rr} 0 0 1 {rr},{rr} " if rr else ""}'
         f'V{y + h - rr:.1f} '
         f'{f"a{rr},{rr} 0 0 1 -{rr},{rr} " if rr else ""}'
         f'H{x + rl:.1f} '
         f'{f"a{rl},{rl} 0 0 1 -{rl},-{rl} " if rl else ""}'
         f'V{y + rl:.1f} '
         f'{f"a{rl},{rl} 0 0 1 {rl},-{rl} " if rl else ""}Z')
    return f'<path d="{d}" fill="{fill}"/>\n'


INSET = 4  # keeps glyph overshoot off the viewBox edge


def header(title, subtitle):
    s = text(INSET, 16, title, size=15, weight="600")
    if subtitle:
        s += text(INSET, 34, subtitle, size=12, fill=MUTED)
    return s


# ── 1. exam_v3 seed spread on the R9700 ──────────────────────────────────────
def chart_seed_variance():
    rows = [
        ("Gemma 4 31B QAT", [11, 12, 12, 12, 5], 12),
        ("Muse Glimmer 30B", [5, 0, 11, 12, 8], 8),
        ("Qwen3.6 35B-A3B MoE + MTP", [6, 11, 6, 7, 10], 7),
        ("Qwen3.8 27B + MTP", [7, 0, 6, 6, 7], 6),
        ("Gemma 4 31B PTQ", [11, 5, 12, 5, 5], 5),
        ("Gemma 4 26B-A4B MoE", [7, 0, 5, 11, 5], 5),
        ("Qwen3.6 27B + MTP", [0, 6, 6, 0, 0], 0),
        ("Gemma 4 E4B", [0, 0, 9, 0, 0], 0),
    ]
    top, row_h = 66, 52
    height = top + len(rows) * row_h + 46
    x0, x1 = PAD_L + 10, W - PAD_R
    sx = lambda v: x0 + (x1 - x0) * v / 13.0
    y_bot = top + len(rows) * row_h - 18

    b = header("exam_v3 on the R9700: five seeds per model",
               "one dot per seed, 13-point exam · amber marker = median")

    for v in range(0, 13, 2):
        if v == 12:  # the ceiling rule owns this position
            continue
        b += (f'<line x1="{sx(v):.1f}" y1="{top - 12}" x2="{sx(v):.1f}" '
              f'y2="{y_bot}" stroke="{GRID}" stroke-width="1"/>\n')
    for v in range(0, 14, 2):
        b += text(sx(v), y_bot + 18, str(v), size=11, fill=MUTED, anchor="middle")
    b += text(sx(6.5), y_bot + 40, "score / 13", size=12, fill=MUTED, anchor="middle")

    ceiling = sx(12)
    b += (f'<line x1="{ceiling:.1f}" y1="{top - 12}" x2="{ceiling:.1f}" '
          f'y2="{y_bot}" stroke="{AMBER}" stroke-width="1" stroke-dasharray="4 3" '
          f'opacity="0.8"/>\n')

    for i, (name, scores, med) in enumerate(rows):
        cy = top + i * row_h + 10
        b += text(x0 - 24, cy + 4, name, size=13, anchor="end")
        # spread rule: min→max, so the range reads before the individual dots
        b += (f'<line x1="{sx(min(scores)):.1f}" y1="{cy:.1f}" '
              f'x2="{sx(max(scores)):.1f}" y2="{cy:.1f}" stroke="{GRID}" '
              f'stroke-width="2"/>\n')
        counts = {}
        for v in sorted(scores):
            k = counts.get(v, 0)
            counts[v] = k + 1
            # stack repeats vertically so ties stay countable
            dy = (k - (scores.count(v) - 1) / 2) * 11
            b += (f'<circle cx="{sx(v):.1f}" cy="{cy + dy:.1f}" r="5" fill="{BLUE}" '
                  f'stroke="{SURFACE}" stroke-width="2"/>\n')
        # median sits below the stack where nothing can occlude it
        mxp, myp = sx(med), cy + 26
        b += (f'<path d="M{mxp:.1f},{myp - 7:.1f} L{mxp + 5:.1f},{myp:.1f} '
              f'L{mxp - 5:.1f},{myp:.1f} Z" fill="{AMBER}"/>\n')

    b += text(x1, y_bot + 40, "dashed → effective ceiling, 12", size=11,
              fill=MUTED, anchor="end")
    return svg(height, b, "exam_v3 scores on the R9700, five seeds per model")


# ── 2. Framework 13 vs R9700 decode throughput ───────────────────────────────
def chart_throughput():
    rows = [
        ("Framework 13 · Radeon 890M", "Qwen 35B-A3B MoE + MTP", 11.6, AMBER),
        ("R9700 · same build", "Qwen 35B-A3B MoE + MTP", 126.7, BLUE),
        ("R9700 · dense", "Gemma 4 31B QAT, no drafter", 24.5, BLUE),
        ("R9700 · dense + MTP", "Gemma 4 31B QAT, drafter n=4", 56.3, BLUE),
    ]
    top, row_h, bh = 72, 46, 20
    height = top + len(rows) * row_h + 30
    x0, x1 = PAD_L, W - PAD_R - 46
    mx = 130.0
    sx = lambda v: (x1 - x0) * v / mx

    b = header("Decode throughput, identical GGUF where marked",
               "tokens/s at ~10k generated tokens, reasoning on")
    b += (f'<rect x="{INSET}" y="46" width="10" height="10" rx="2" fill="{AMBER}"/>\n'
          + text(INSET + 16, 55, "Framework 13", size=12, fill=MUTED)
          + f'<rect x="{INSET + 112}" y="46" width="10" height="10" rx="2" fill="{BLUE}"/>\n'
          + text(INSET + 128, 55, "hopper / R9700", size=12, fill=MUTED))

    for i, (name, sub, v, colour) in enumerate(rows):
        y = top + i * row_h
        b += text(x0 - 14, y + 10, name, size=13, anchor="end")
        b += text(x0 - 14, y + 25, sub, size=11, fill=MUTED, anchor="end")
        b += bar(x0, y, sx(v), bh, colour)
        b += text(x0 + sx(v) + 10, y + 15, f"{v:g}", size=13, weight="600")

    b += text(INSET, height - 8, "10.9× on the identical MoE build; both machines "
              "measured under powersave", size=11, fill=MUTED)
    return svg(height, b, "Decode throughput, Framework 13 versus R9700")


# ── 3. exam_v4 weighted score ────────────────────────────────────────────────
def chart_scores():
    rows = [
        ("qwen36-27b-q6", 1, 17, 2),
        ("qwen36-27b", 1, 15, 3),
        ("qwen38-27b", 1, 16, 1),
        ("qwen36-35b-moe", 1, 14, 2),
        ("muse-glimmer-30b", 1, 14, 1),
        ("gemma-26b-moe", 1, 11, 2),
        ("gemma-31b-qat", 1, 12, 1),
    ]
    top, row_h, bh = 76, 40, 20
    height = top + len(rows) * row_h + 30
    x0, x1 = PAD_L, W - PAD_R - 74
    max_score = 64  # domain30: 1 easy x1 + 24 medium x2 + 5 hard x3
    sx = lambda v: (x1 - x0) * v / max_score

    b = header("exam_v4: weighted score on domain30",
               "30 in-domain Terminal-Bench 2.1 tasks, one attempt each · easy 1, "
               "medium 2, hard 3 · max 64")
    lx = INSET
    for tier, label in (("easy", "easy"), ("medium", "medium"), ("hard", "hard")):
        b += f'<rect x="{lx}" y="46" width="10" height="10" rx="2" fill="{TIER[tier]}"/>\n'
        b += text(lx + 16, 55, label, size=12, fill=MUTED)
        lx += 78

    for i, (name, e, m, h) in enumerate(rows):
        y = top + i * row_h
        pts = [("easy", e * 1), ("medium", m * 2), ("hard", h * 3)]
        total = sum(p for _, p in pts)
        b += text(x0 - 14, y + 15, name, size=13, anchor="end")
        b += (f'<rect x="{x0}" y="{y}" width="{sx(max_score):.1f}" height="{bh}" rx="4" '
              f'fill="{GRID}" opacity="0.5"/>\n')
        cx = x0
        drawn = [(t, p) for t, p in pts if p > 0]
        for j, (tier, p) in enumerate(drawn):
            w = sx(p) - (2 if j < len(drawn) - 1 else 0)  # 2px surface gap
            b += bar(cx, y, w, bh, TIER[tier],
                     round_left=(j == 0), round_right=(j == len(drawn) - 1))
            cx += sx(p)
        b += text(x0 + sx(max_score) + 12, y + 15,
                  f"{total}/{max_score} ({round(100 * total / max_score)}%)", size=13, weight="600")

    b += text(INSET, height - 8, "tasks solved: 20, 19, 18, 17, 16, 14, 14 of 30", size=11, fill=MUTED)
    return svg(height, b, "exam_v4 weighted scores by difficulty tier")


# ── 4. wall-clock cost ───────────────────────────────────────────────────────
def chart_runtime():
    rows = [
        ("qwen38-27b", 6.10, "6h06m", 18),
        ("muse-glimmer-30b", 5.02, "5h01m", 16),
        ("qwen36-27b-q6", 4.90, "4h54m", 20),
        ("gemma-31b-qat", 4.80, "4h48m", 14),
        ("qwen36-27b", 4.73, "4h44m", 19),
        ("gemma-26b-moe", 4.55, "4h33m", 14),
        ("qwen36-35b-moe", 4.27, "4h16m", 17),
    ]
    top, row_h, bh = 76, 40, 20
    height = top + len(rows) * row_h + 32
    x0, x1 = PAD_L, W - PAD_R - 96
    mx = 7.0
    sx = lambda v: (x1 - x0) * v / mx

    b = header("What 30 tasks cost in wall-clock time",
               "one attempt per task, one trial at a time · 34h25m total")
    b += text(INSET, 55, "every task capped at 20 minutes of agent time", size=12, fill=MUTED)

    for i, (name, h, label, solved) in enumerate(rows):
        y = top + i * row_h
        b += text(x0 - 14, y + 15, name, size=13, anchor="end")
        b += bar(x0, y, sx(h), bh, BLUE)
        b += text(x0 + sx(h) + 10, y + 15, f"{label}  ·  {solved}/30 solved",
                  size=13, fill=FG)

    b += text(INSET, height - 8, "the 30 tasks sum to 8h12m of agent timeout, the "
              "ceiling for a model that fails everything", size=11, fill=MUTED)
    return svg(height, b, "Wall-clock runtime per model on domain30")


# ── 5. per-model throughput observed during the exam runs ────────────────────
def chart_throughput_by_model():
    """Decode and prefill throughput per model, from the monitoring sidecar.

    Two panels rather than one chart with two y-scales: tg/s and pp/s differ by
    roughly 10x, and a dual axis would invent a relationship between them. Each
    panel carries its own scale and its own hue; row order is identical in both
    so a model can be tracked down the figure.

    Numbers are means over the exam windows, so they are rough - real agentic
    load with prompt-cache hits and swaps in it, not a controlled bench.
    `gemma-e4b` is in the dashboard but was never an exam_v4 arm, so it is left
    out here; `qwen-27b-mtp-q6` ran before the sidecar was scraping it.
    """
    decode = [
        ("qwen-35b-moe-mtp", 118.0),
        ("gemma-26b-moe", 110.0),
        ("qwen-27b-mtp", 49.0),
        ("gemma-31b-qat", 46.4),
        ("muse-glimmer-30b", 42.3),
    ]
    prefill = [
        ("qwen-35b-moe-mtp", 1256),
        ("gemma-26b-moe", 949),
        ("qwen-27b-mtp", 394),
        ("gemma-31b-qat", 365),
        ("muse-glimmer-30b", 345),
    ]
    row_h, bh = 34, 18
    panel_gap = 30
    top_a = 74
    top_b = top_a + len(decode) * row_h + panel_gap
    height = top_b + len(prefill) * row_h + 26
    x0, x1 = PAD_L, W - PAD_R - 58

    b = header("Throughput per model during the exam runs",
               "rough pp/s and tg/s captured from the monitoring sidecar "
               "while the exams executed")

    def panel(y_label, title, rows, mx, colour, fmt):
        s = text(INSET, y_label, title, size=13, weight="600")
        sx = lambda v: (x1 - x0) * v / mx
        for i, (name, v) in enumerate(rows):
            y = y_label + 14 + i * row_h
            s_ = text(x0 - 14, y + 13, name, size=13, anchor="end")
            s_ += bar(x0, y, sx(v), bh, colour)
            s_ += text(x0 + sx(v) + 10, y + 13, fmt(v), size=13, weight="600")
            s += s_
        return s

    b += panel(top_a - 14, "Decode  ·  tokens/s", decode, 130.0, BLUE,
               lambda v: f"{v:g}")
    b += panel(top_b - 14, "Prefill  ·  prompt tokens/s", prefill, 1400.0, AMBER,
               lambda v: f"{v:,}")

    b += text(INSET, height - 6,
              "means over each run window · MoE models decode and prefill far "
              "faster than the dense ones", size=11, fill=MUTED)
    return svg(height, b, "Decode and prefill throughput per model during the "
                          "exam_v4 runs")


def chart_radiance_vs_llama():
    """Qwen3.8-27B tg and pp on llama.cpp and Radiance, for part 7.

    Two panels, one scale each (tg and pp differ ~30x). Colour is the engine,
    the same in both panels; row order is identical so a row can be tracked
    down the figure. "synthetic" is bench.py (1024-token answer, 12.2K-token
    cold prompt, greedy, one request); "agent load" is per-request server
    timings from exam runs: llama.cpp b12977 on domain30 (prompts of 512+ new
    tokens), Radiance 2.2.0 on strat20 (uncached prompts). Sources: wiki
    llm-exam-suite and part 7's tables.
    """
    engine = {"llama.cpp": AMBER, "Radiance": BLUE}
    rows = [  # (label, engine, tg tok/s, pp tok/s)
        ("synthetic · llama.cpp b12359", "llama.cpp", 54.0, 1002),
        ("synthetic · Radiance 2.2.0", "Radiance", 93.6, 2924),
        ("agent load · llama.cpp b12977", "llama.cpp", 53.0, 757),
        ("agent load · Radiance 2.2.0", "Radiance", 89.7, 2310),
    ]
    row_h, bh = 32, 18
    panel_gap = 34
    top_a = 92
    top_b = top_a + len(rows) * row_h + panel_gap
    height = top_b + len(rows) * row_h + 26
    x0, x1 = PAD_L + 20, W - PAD_R - 58

    b = header("Qwen3.8-27B: Radiance against llama.cpp on the R9700",
               "same model at 4-bit, one request at a time")
    lx = INSET
    for name, colour in engine.items():
        b += bar(lx, 48, 12, 12, colour, r=2, round_left=True)
        b += text(lx + 18, 58, name, size=12, fill=FG)
        lx += 18 + 8 * len(name) + 24

    def panel(y_label, title, idx, mx, fmt):
        s = text(INSET, y_label, title, size=13, weight="600")
        sx = lambda v: (x1 - x0) * v / mx
        for i, row in enumerate(rows):
            y = y_label + 14 + i * row_h
            v = row[idx]
            s += text(x0 - 14, y + 13, row[0], size=13, anchor="end")
            s += bar(x0, y, sx(v), bh, engine[row[1]])
            s += text(x0 + sx(v) + 10, y + 13, fmt(v), size=13, weight="600")
        return s

    b += panel(top_a - 14, "Generation (tg)  ·  tokens/s", 2, 100.0, lambda v: f"{v:g}")
    b += panel(top_b - 14, "Prompt processing (pp)  ·  prompt tokens/s", 3, 3000.0,
               lambda v: f"{v:,}")
    b += text(INSET, height - 6,
              "Radiance: about 1.7x on tg and 3x on pp · same score on domain30, 42 vs 43",
              size=11, fill=MUTED)
    return svg(height, b, "Qwen3.8-27B generation and prompt-processing speed on "
                          "llama.cpp and Radiance")


def chart_december_tg():
    """Generation speed under agent load for every December run, for part 7.

    One panel (tg only): Inkling's and Qwen4-on-Radiance's prompt processing
    wasn't recorded, because the Radiance test container isn't scraped and its
    log went with it. Inkling's tg is three requests sampled from the container
    log mid-run (139, 135, 133); Qwen4 on Radiance is the HDD-bound run stopped
    after 4 tasks. Qwen3.8 on Radiance is its strat20 run (no domain30 metrics).
    """
    engine = {"llama.cpp": AMBER, "Radiance": BLUE}
    rows = [  # (label, engine, tg tok/s, value label)
        ("Inkling-2-Mini · Radiance 2.6.0", "Radiance", 135.0, "~135"),
        ("Qwen3.8-27B · Radiance 2.2.0", "Radiance", 89.7, "90"),
        ("Qwen4-35B-A3B · llama.cpp b12977", "llama.cpp", 85.3, "85"),
        ("Qwen3.8-27B · llama.cpp b12977", "llama.cpp", 53.4, "53"),
        ("Qwen4-35B-A3B · Radiance, HDD", "Radiance", 30.2, "30"),
    ]
    row_h, bh = 32, 18
    top = 92
    height = top + len(rows) * row_h + 26
    x0, x1 = PAD_L + 40, W - PAD_R - 58
    sx = lambda v: (x1 - x0) * v / 150.0

    b = header("Generation speed during the December exam runs",
               "tokens/s per request, one request at a time, 4-bit models")
    lx = INSET
    for name, colour in engine.items():
        b += bar(lx, 48, 12, 12, colour, r=2, round_left=True)
        b += text(lx + 18, 58, name, size=12, fill=FG)
        lx += 18 + 8 * len(name) + 24
    for i, (name, eng, v, lab) in enumerate(rows):
        y = top - 14 + i * row_h
        b += text(x0 - 14, y + 13, name, size=13, anchor="end")
        b += bar(x0, y, sx(v), bh, engine[eng])
        b += text(x0 + sx(v) + 10, y + 13, lab, size=13, weight="600")
    b += text(INSET, height - 6,
              "Inkling: sampled mid-run · Qwen4 on Radiance: model file on hard drives, "
              "stopped after 4 tasks", size=11, fill=MUTED)
    return svg(height, b, "Generation speed in tokens per second for each December run")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("exam-v3-seed-variance", chart_seed_variance),
                     ("throughput-fw13-vs-r9700", chart_throughput),
                     ("exam-v4-scores", chart_scores),
                     ("exam-v4-runtime", chart_runtime),
                     ("exam-v4-throughput-by-model", chart_throughput_by_model)):
        path = OUT / f"{name}.svg"
        path.write_text(fn())
        print(f"wrote {path}")
    qwen4 = OUT.parent / "qwen4"
    qwen4.mkdir(parents=True, exist_ok=True)
    path = qwen4 / "radiance-vs-llamacpp-qwen38.svg"
    path.write_text(chart_radiance_vs_llama())
    print(f"wrote {path}")
    path = qwen4 / "december-tg-by-run.svg"
    path.write_text(chart_december_tg())
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
