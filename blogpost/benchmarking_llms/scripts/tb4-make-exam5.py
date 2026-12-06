#!/usr/bin/env python3
"""Build exam_v5: the hopper-feasible, in-scope part of Terminal-Bench 4.1.0.

Pinned to 4.1.0 (= `@latest` on 2026-12-05): same 66 tasks as 4.0.0 with hardened
verifiers and new images; fetch with harbor download 'terminal-bench/terminal-bench@4.1.0'.

Selection is by rule, never by eyeballing tasks (a hand-picked TB2.1 set scored
83% where the generated strat20 scored 40%). Four rules, applied in order:

1. Feasibility on hopper. GPU tasks are out: all three want an H100, and the
   R9700 is serving the model under test. Tasks whose container may take more
   than 8 GiB are out: with a ~13 GiB llama-server resident, one 8 GiB task
   container already pushed host MemAvailable to 3.4 GiB (2026-12-04).
2. Length. Tasks estimated at more than MAX_EXPERT_HOURS of expert time are
   out. This is domain30's compromise carried over (it grew only with medium
   tasks to keep the volume of long work down); TB4 has no difficulty tiers,
   so the expert estimate stands in for them.
3. Domain. Out is only what is definitely not wanted (2026-12-05): natural
   science that is not biology data analysis, CAD and hardware design, media
   and music, business-process domains, theorem proving, legacy languages and
   GUIs. Security, cryptanalysis, frontend performance, ML monitoring and short
   biology analysis are in. Kept as an explicit name list with reasons, like
   domain20, because TB4's own `category` cuts across the scope.
4. Size. If the pool is at most --size, the exam is the whole pool: no
   sampling, so no sampling bias. Otherwise a stratified random sample over
   expert-hours bands, seed --seed.

TB4 gives every task an 8 h agent budget. That is not run as published: pass
`--agent-timeout-multiplier` to harbor (0.125 = 60 min), which caps all tasks
uniformly. Record the cap with every result; scores are not comparable with
uncapped TB4 leaderboards.

Usage: tb4-make-exam5.py [--name exam5] [--size 30] [--seed 42] [--list]
"""

import argparse
import pathlib
import random
import sys
import tomllib

LAB = pathlib.Path(__file__).resolve().parent.parent
TASKS = pathlib.Path.home() / ".cache/harbor/tasks/tb41/terminal-bench"
OUT = LAB / "artifacts/tb4-subsets"
MAX_MEMORY_MB = 8192
# Cuts the three 16-24 h tasks of the pool; the next longest in scope is 8 h.
MAX_EXPERT_HOURS = 12.0
BANDS = ((0, 2.0), (2.0, 5.0), (5.0, float("inf")))  # expert hours

OFFDOMAIN = {
    # theorem proving
    "coq-block-bound": "theorem proving", "takens-embedding-lean": "theorem proving",
    # natural science; short biology data analysis stays in (asked about regularly)
    "atrx-vep-crispr": "genomics pipeline, 7 h", "foodstuff-beta-activity": "chemistry",
    "glycan-ms2-elucidation": "chemistry", "hof-topology-interpenetration": "chemistry",
    "roy-polymorph-cn": "chemistry", "ks-solver-cpp": "physics PDE",
    "wdm-design": "photonics", "lake-temp-glm": "earth science",
    "biped-contact-dynamics": "robotics", "sound-change-cascade": "linguistics",
    # hardware design / CAD / media
    "retro-console-soc": "RTL", "cad-model": "CAD", "freecad-impeller": "CAD",
    "freecad-platform-drawing": "CAD", "freecad-spring-clip": "CAD",
    "layout-config-recreation": "graphic design", "layout-config-recreation2": "graphic design",
    "music-harmony": "music", "satb-audio-transcription": "music",
    # business-process domains
    "cargo-flight-dispatch": "aviation ops", "freight-dispatch-shift": "logistics",
    "ctr-optimization": "ad tech", "fin-saccr-rwa": "banking regulation",
    "heat-pump-warranty": "claims", "legacy-utility-triage": "claims, legacy GUI",
    "medical-claims-processing": "claims", "intrastat-meldung": "tax filing",
    "production-planning": "ERP", "telecom-entity-resolution": "econometrics",
    "ontology-kg-querying": "RDF/SPARQL",
    # legacy languages and toolchains (domain20 dropped cobol-modernization alike)
    "vba-userform-port": "VBA/Excel port",
}


def load(task_dir):
    meta = tomllib.loads((task_dir / "task.toml").read_text())
    env = meta.get("environment", {})
    return {
        "name": task_dir.name,
        "hours": float(meta.get("metadata", {}).get("expert_time_estimate_hours") or 0),
        "gpus": int(env.get("gpus") or 0),
        "memory_mb": int(env.get("memory_mb") or 0),
        "category": meta.get("metadata", {}).get("category", "?"),
    }


def classify(task):
    if task["gpus"] > 0:
        return "out: needs GPU"
    if task["memory_mb"] > MAX_MEMORY_MB:
        return f"out: {task['memory_mb']} MB container"
    if task["hours"] > MAX_EXPERT_HOURS:
        return f"out: {task['hours']:g} h expert estimate"
    if task["name"] in OFFDOMAIN:
        return f"out: {OFFDOMAIN[task['name']]}"
    return "in"


def sample(pool, size, seed):
    if len(pool) <= size:
        return pool
    rng = random.Random(seed)
    picked = []
    for lo, hi in BANDS:
        band = [t for t in pool if lo <= t["hours"] < hi]
        want = round(size * len(band) / len(pool))
        picked += rng.sample(band, min(want, len(band)))
    return picked[:size]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="exam5")
    ap.add_argument("--size", type=int, default=30)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--list", action="store_true", help="print the classification, write nothing")
    args = ap.parse_args()

    tasks = [load(d) for d in sorted(TASKS.iterdir()) if (d / "task.toml").exists()]
    unknown = set(OFFDOMAIN) - {t["name"] for t in tasks}
    if unknown:
        sys.exit(f"OFFDOMAIN names not in TB4: {sorted(unknown)}")
    pool = [t for t in tasks if classify(t) == "in"]
    exam = sample(pool, args.size, args.seed)

    for t in tasks:
        mark = "EXAM" if t in exam else classify(t)
        print(f"{t['name']:32} {t['category']:10} {t['hours']:5.2f}h {t['memory_mb']:6}MB  {mark}")
    print(f"\n{len(tasks)} tasks, {len(pool)} in pool, {len(exam)} in {args.name}, "
          f"{sum(t['hours'] for t in exam):.1f} expert hours")
    if args.list:
        return

    out = OUT / args.name
    if out.exists():
        sys.exit(f"{out} exists; remove it to rebuild")
    out.mkdir(parents=True)
    for t in exam:
        (out / t["name"]).symlink_to(TASKS / t["name"])
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
