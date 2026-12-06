---
title: "Qwen4, Inkling-2-Mini and Qwen3.8 on an R9700 (llama.cpp and Radiance)"
date: 2026-12-06T12:00:00Z
---

*December 2026*[^1]

> **Work in progress.** Qwen4 on Radiance is waiting on a storage fix; every number here is from a
> finished run unless marked.

*Part 7/7 — **Part 7** ← [Part 6](https://blog.mfilipe.eu/post/local-llm-terminal-bench/) ← [Part 5](https://blog.mfilipe.eu/post/local-llm-dense-models-r9700/) ← [Part 4](https://blog.mfilipe.eu/post/benchmarking_llms-v3-rebuild/) ← [Part 3](https://blog.mfilipe.eu/post/local-llm-coding-harder-test/) ← [Part 2](https://blog.mfilipe.eu/post/local-llm-performance-framework13/) ← [Part 1](https://blog.mfilipe.eu/post/benchmarking-local-llms-go-coding/)*

[^1]: Co-authored with Claude Opus 5.5.

Two models came out since my last runs, Qwen4-35B-A3B and Inkling-2-Mini, and in November I moved my
daily Qwen3.8-27B from llama.cpp to [Radiance](https://codeberg.org/StillDeadcode/radiance), an inference
engine written for AMD's RDNA4 cards. This post runs each model on each engine that serves it, on the
exam from [Part 6](https://blog.mfilipe.eu/post/local-llm-terminal-bench/), and measures score and speed.

Everything ran on the same Radeon AI PRO R9700 (32 GiB) on `domain30`: 30 Terminal-Bench 2.1 tasks,
20 minutes each, one attempt, scored easy 1 / medium 2 / hard 3 for a maximum of 64. Thinking on,
capped at 8192 tokens per turn, 131072 tokens of context, the terminus-2 agent.

## What did they score?

![domain30 score per model and engine: Qwen3.8-27B on llama.cpp 43/64, Qwen3.8-27B on Radiance 42/64, Qwen4-35B-A3B on llama.cpp 42/64, Inkling-2-Mini on Radiance 38/64, Qwen4-35B-A3B on Radiance stopped after 4 tasks](/images/qwen4/p7-scores.svg)

| model | engine | score /64 | easy | medium | hard | tasks | hit 20 min | runtime |
|---|---|---|---|---|---|---|---|---|
| Qwen3.8-27B | llama.cpp b12977 | **43** | 1/1 | 18/24 | 2/5 | 21/30 | 9 | 4h58m |
| Qwen3.8-27B | Radiance 2.2.0 | **42** | 1/1 | 16/24 | 3/5 | 20/30 | 8 | 4h39m |
| Qwen4-35B-A3B | llama.cpp b12977 | **42** | 1/1 | 16/24 | 3/5 | 20/30 | 14 | 6h08m |
| Inkling-2-Mini | Radiance 2.6.0 | **38** | 1/1 | 17/24 | 1/5 | 19/30 | 6 | 4h30m |
| Qwen4-35B-A3B | Radiance 2.6.0 | stopped | | | | 0/4 | | **WIP:** re-run |

Three runs within a point of each other, and a 1-point gap is within the noise of one attempt per
task. All four finished runs beat every August run, whose best was 41; the other December re-runs
are in [Part 6](https://blog.mfilipe.eu/post/local-llm-terminal-bench/).

## How fast are they?

Measured per request during the exam runs themselves, one request at a time. Sorted by prompt
processing (pp), with generation (tg) in the same order:

![Prompt processing during the exam runs: Qwen3.8-27B on Radiance 2,310 tok/s, Qwen4-35B-A3B on llama.cpp 1,569, Qwen3.8-27B on llama.cpp 757; Inkling-2-Mini and Qwen4 on Radiance not recorded](/images/qwen4/p7-pp.svg)

![Generation during the exam runs, same order: Qwen3.8-27B on Radiance 90 tok/s, Qwen4-35B-A3B on llama.cpp 85, Qwen3.8-27B on llama.cpp 53, Inkling-2-Mini on Radiance about 135, Qwen4-35B-A3B on Radiance from hard drives 30](/images/qwen4/p7-tg.svg)

- **Radiance against llama.cpp on the same Qwen3.8-27B**: about 1.7x on tg and 3x on pp.
- **Qwen4 on llama.cpp** is about as fast as Qwen3.8 on Radiance: it's a mixture of experts with about
  3B active parameters out of 35B.
- **Inkling-2-Mini** generates fastest, about 135 tok/s, sampled from the server log mid-run.
- **Two pp bars are missing.** The Radiance test container wasn't monitored and its log went with it.
  **WIP:** a synthetic benchmark of all five after the sweep.
- **Qwen4 on Radiance** read a 19 GiB lookup table from hard drives on every token, hence 30 tok/s
  (see [below](#why-isnt-qwen4-on-radiance)).

For Qwen3.8 there's also a synthetic benchmark (1024-token answer, 12.2K-token cold prompt) and my
daily traffic:

| Qwen3.8-27B | tg | pp | measured on |
|---|---|---|---|
| llama.cpp b12359 | 54 tok/s | 1002 tok/s | synthetic: 1024-token answer, 12.2K-token cold prompt |
| Radiance 2.2.0 | **94 tok/s** | **2924 tok/s** | the same synthetic benchmark |
| llama.cpp b12977 | 53 tok/s | 757 tok/s | the `domain30` run, 375 requests, prompts of 512+ new tokens |
| Radiance 2.2.0 | **90 tok/s** | **2310 tok/s** | the `strat20` run in November, same agent, uncached prompts |
| Radiance 2.2.0 | 82 tok/s | 2170 tok/s | my daily traffic since 21 November, 347 requests |

Six hundred llama.cpp builds between b12359 and b12977 didn't move the dense model: 53-54 tok/s
either way. The quants differ: UD-Q4_K_XL on llama.cpp is 5.12 bits per weight, Radiance's IQ4R
4.79, and Radiance drafts with DFlash2 where llama.cpp uses the model's MTP head.

## Does the speed change the score?

No. Same model, same tasks, same day:

| Qwen3.8-27B | llama.cpp b12977 | Radiance 2.2.0 |
|---|---|---|
| score /64 | **43** | **42** |
| easy / medium / hard | 1/1, 18/24, 2/5 | 1/1, 16/24, 3/5 |
| tasks solved | 21/30 | 20/30 |
| hit the 20-minute cap | 9 | 8 |
| runtime | 4h58m | **4h39m** |
| median task / median solved task | 7.1 / 5.6 min | 7.5 / 5.5 min |
| agent turns, all tasks | 372 | 444 |
| tokens generated, all tasks | 0.62M | 0.83M |

The two runs agree on 27 of 30 tasks. llama.cpp solved `extract-elf` and `sqlite-db-truncate`,
Radiance solved `cancel-async-tasks`. With one attempt each, that's noise.

The runtime gap is only 6%, for three reasons:

- A task spends much of its time running builds and tests in its container, which the engine doesn't
  touch.
- A task that hits the cap takes 20 minutes on any engine.
- Radiance spent its speed on more work, not on finishing sooner: 19% more turns and 34% more tokens
  in about the same time, with the same pass count.

So the speed is something I feel in daily use, waiting on each answer, and this exam mostly doesn't
measure it. I'm keeping Radiance for Qwen3.8.

## Where does Qwen4-35B-A3B land?

At 42, level with Qwen3.8. It's a mixture of experts with about 3B active parameters out of 35B, so
on llama.cpp it's as fast as Qwen3.8 is on Radiance:

| Qwen4-35B-A3B, llama.cpp b12977 | tg | pp |
|---|---|---|
| synthetic benchmark | 96.5 tok/s | 2929 tok/s |
| the `domain30` run, 1173 requests | 85 tok/s | 1569 tok/s (prompts of 512+ new tokens) |

It's still the slowest to finish: 6h08m, 14 tasks at the cap, and a median of 8.7 minutes on the
tasks it solves against 5.5 for Qwen3.8. It generated 1.07M tokens over the run, the most of any
model, so it writes and checks more per task.

On `strat20`, the random subset I dropped, Qwen4 scored 30/46 and led Qwen3.8 by 8 points. Most of
that lead was on tasks `domain30` leaves out: FEAL cryptanalysis, DNA primer design, COBOL. On my
own kind of work the two are level.

Its native context is 1,048,576 tokens. At 131072 it used 26.1 GiB of the card. Only 11 of its 41
layers keep a KV cache (the rest are linear attention with a fixed state), so 131072 tokens of
`q8_0` cache is about 1.5 GiB, and tg held at 83-87 tok/s from empty context to past 64K.

### Why isn't Qwen4 on Radiance?

Radiance 2.6.0 serves Qwen4, but 19 GiB of its 40.5 GiB model file is a lookup table that Radiance
reads from disk on every token, and my models sit on a pool of hard drives. It generated 30 tok/s
with the CPU 31% in iowait, a third of llama.cpp's speed, so I stopped it after 4 tasks. Keeping the
table in RAM needs 23 GiB free, more than this machine has.

> **WIP:** re-run with the table on an SSD.

## How does Inkling-2-Mini do?

Inkling-2-Mini is a mixture-of-experts model from Thinking Machines (24 layers, 128 routed experts
each), with a vision tower. Radiance 2.3.0 and later run it as a 14.4 GiB file with a DFlash2 drafter
that proposes 7 tokens per step. The whole model sits on the card, so the drives don't matter.

| Inkling-2-Mini, Radiance 2.6.0 | |
|---|---|
| score /64 | **38** |
| easy / medium / hard | 1/1, 17/24, 1/5 |
| tasks solved | 19/30 |
| hit the 20-minute cap | 6 |
| runtime | 4h30m, the fastest run |
| median solved task | **3.9 min**, the fastest |
| tg | about 135 tok/s |
| agent turns, all tasks | 635, the most |
| tokens generated, all tasks | 0.59M, the fewest |

It works in many short turns: the most turns and the fewest tokens of any run. On the medium tier it
matches the top three. The 4-5 point gap is all in the hard tier, 1 of 5 against 2-3. It's the only
model this month to solve `mailman` (a mail server with mailing lists).

## What about the scores since August?

Qwen3.8-27B scored 36 in August on llama.cpp b10362 and 43 now. I can't say which part did it:
the llama.cpp build changed, Unsloth re-quantized the model in November, and the median task took 7
minutes now against 12-15 in August. Under a 20-minute cap, finishing sooner means fewer tasks cut
off. The other re-runs are in [Part 6](https://blog.mfilipe.eu/post/local-llm-terminal-bench/).

## What did each model solve?

Columns: Qwen3.8 llama.cpp, Qwen3.8 Radiance, Qwen4 llama.cpp, Inkling Radiance.

| task | tier | 3.8 llama | 3.8 Rad | Qwen4 | Inkling |
|---|---|---|---|---|---|
| `fix-git` | easy | ✅ | ✅ | ✅ | ✅ |
| `build-cython-ext` | medium | · | · | · | · |
| `build-pov-ray` | medium | · | · | · | · |
| `code-from-image` | medium | ✅ | ✅ | · | ✅ |
| `compile-compcert` | medium | · | · | · | · |
| `constraints-scheduling` | medium | ✅ | ✅ | ✅ | ✅ |
| `crack-7z-hash` | medium | ✅ | ✅ | ✅ | ✅ |
| `custom-memory-heap-crash` | medium | · | · | · | · |
| `db-wal-recovery` | medium | ✅ | ✅ | ✅ | · |
| `extract-elf` | medium | ✅ | · | ✅ | · |
| `git-multibranch` | medium | ✅ | ✅ | ✅ | ✅ |
| `headless-terminal` | medium | ✅ | ✅ | · | ✅ |
| `hf-model-inference` | medium | ✅ | ✅ | ✅ | ✅ |
| `kv-store-grpc` | medium | ✅ | ✅ | ✅ | ✅ |
| `large-scale-text-editing` | medium | ✅ | ✅ | ✅ | ✅ |
| `log-summary-date-ranges` | medium | ✅ | ✅ | ✅ | ✅ |
| `mailman` | medium | · | · | · | ✅ |
| `multi-source-data-merger` | medium | ✅ | ✅ | ✅ | ✅ |
| `nginx-request-logging` | medium | ✅ | ✅ | ✅ | ✅ |
| `openssl-selfsigned-cert` | medium | ✅ | ✅ | ✅ | ✅ |
| `qemu-startup` | medium | · | · | · | · |
| `regex-log` | medium | ✅ | ✅ | ✅ | ✅ |
| `sqlite-db-truncate` | medium | ✅ | · | ✅ | ✅ |
| `sqlite-with-gcov` | medium | ✅ | ✅ | ✅ | ✅ |
| `vulnerable-secret` | medium | ✅ | ✅ | ✅ | ✅ |
| `cancel-async-tasks` | hard | · | ✅ | ✅ | · |
| `configure-git-webserver` | hard | ✅ | ✅ | ✅ | · |
| `fix-code-vulnerability` | hard | ✅ | ✅ | ✅ | ✅ |
| `torch-pipeline-parallelism` | hard | · | · | · | · |
| `video-processing` | hard | · | · | · | · |

Four of the tasks nobody solved (`build-pov-ray`, `video-processing`, `compile-compcert`,
`custom-memory-heap-crash`) need far more than 20 minutes; Terminal-Bench's own budgets for them
run from 30 to 200 minutes.

## Caveats

- **One attempt per model.** I haven't measured run-to-run noise, so a 1-2 point gap is not a
  ranking.
- **The Radiance speed numbers come from different workloads** than the llama.cpp exam run: a
  `strat20` run and my daily traffic. The synthetic benchmark is the like-for-like comparison.
- **The quants differ between engines**: UD-Q4_K_XL is 5.12 bits per weight, IQ4R 4.79.

## What's next

- **Qwen4 on Radiance**, with its lookup table on SSD.
- **Qwen4 on Loom**, AMD's new engine, which also streams that table from the model file. Same fix
  first.
- **Run-to-run noise**: a second run of the top three.
