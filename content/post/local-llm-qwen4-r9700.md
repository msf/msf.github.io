---
title: "Qwen4, Inkling-2-Mini and Qwen3.8 on an R9700 (llama.cpp and Radiance)"
date: 2026-12-06T12:00:00Z
---

*December 2026*[^1]

**Qwen4 + Radiance is the new local king of the hill:** it ties the best score here (42, a point
from the top and within the noise) at twice the generation speed and five times the prompt speed of
any other run, and it's now my daily model.

*Updated 7 December: Qwen4's exam on Radiance, with its lookup table on the NVMe, a synthetic speed
benchmark, and the RAM Radiance needs to hold that table in memory (26 GiB, not 23).*

*Part 7/7 — **Part 7** ← [Part 6](https://blog.mfilipe.eu/post/local-llm-terminal-bench/) ← [Part 5](https://blog.mfilipe.eu/post/local-llm-dense-models-r9700/) ← [Part 4](https://blog.mfilipe.eu/post/benchmarking_llms-v3-rebuild/) ← [Part 3](https://blog.mfilipe.eu/post/local-llm-coding-harder-test/) ← [Part 2](https://blog.mfilipe.eu/post/local-llm-performance-framework13/) ← [Part 1](https://blog.mfilipe.eu/post/benchmarking-local-llms-go-coding/)*

[^1]: Co-authored with Claude Opus 5.5.

Two models came out since my last runs, Qwen4-35B-A3B and Inkling-2-Mini, and in November I moved my
daily Qwen3.8-27B from llama.cpp to [Radiance](https://codeberg.org/StillDeadcode/radiance), an inference
engine written for AMD's RDNA4 cards. I ran each model on each engine that serves it, on the exam
from [Part 6](https://blog.mfilipe.eu/post/local-llm-terminal-bench/): `domain30`, 30 Terminal-Bench
2.1 tasks, 20 minutes each, one attempt, scored easy 1 / medium 2 / hard 3 for a maximum of 64. Same
Radeon AI PRO R9700 (32 GiB), all models at 4-bit, thinking on and capped at 8192 tokens per turn,
131072 tokens of context, the terminus-2 agent.

## What did they score?

![domain30 score per model and engine: Qwen3.8-27B on llama.cpp 43/64, Qwen3.8-27B on Radiance 42/64, Qwen4-35B-A3B on Radiance 42/64, Qwen4-35B-A3B on llama.cpp 42/64, Inkling-2-Mini on Radiance 38/64](/images/qwen4/p7-scores.svg)

| model | engine | score /64 | easy | medium | hard | tasks | hit 20 min | runtime |
|---|---|---|---|---|---|---|---|---|
| Qwen3.8-27B | llama.cpp b12977 | **43** | 1/1 | 18/24 | 2/5 | 21/30 | 9 | 4h58m |
| Qwen4-35B-A3B | Radiance 2.6.0 | **42** | 1/1 | 16/24 | 3/5 | 20/30 | 10 | 5h04m |
| Qwen3.8-27B | Radiance 2.2.0 | **42** | 1/1 | 16/24 | 3/5 | 20/30 | 8 | 4h39m |
| Qwen4-35B-A3B | llama.cpp b12977 | **42** | 1/1 | 16/24 | 3/5 | 20/30 | 14 | 6h08m |
| Inkling-2-Mini | Radiance 2.6.0 | **38** | 1/1 | 17/24 | 1/5 | 19/30 | 6 | 4h30m |

Four runs within a point of each other, and a 1-point gap is within the noise of one attempt per
task. All five beat every August run, whose best was 41.

## How fast are they?

Measured per request during the exam runs, one request at a time. Both charts are sorted by prompt
processing (pp):

![Prompt processing during the exam runs: Qwen4-35B-A3B on Radiance 8,069 tok/s, Qwen3.8-27B on Radiance 2,310, Qwen4-35B-A3B on llama.cpp 1,569, Qwen3.8-27B on llama.cpp 757; Inkling-2-Mini not recorded](/images/qwen4/p7-pp.svg)

![Generation during the exam runs, same order: Qwen4-35B-A3B on Radiance 171 tok/s, Qwen3.8-27B on Radiance 90, Qwen4-35B-A3B on llama.cpp 85, Qwen3.8-27B on llama.cpp 53, Inkling-2-Mini on Radiance about 135](/images/qwen4/p7-tg.svg)

- **Qwen4 on Radiance is the fastest run by far**: 171 tok/s tg and 8,069 tok/s pp, 2x and 5x
  Qwen4 on llama.cpp.
- **Radiance makes Qwen3.8-27B about 1.7x faster on tg and 3x on pp** than llama.cpp.
- **Qwen4 on llama.cpp is about as fast as Qwen3.8 on Radiance**: it's a mixture of experts with about
  3B of its 35B parameters active per token.
- **Inkling-2-Mini generates at about 135 tok/s.** Its pp wasn't recorded during the exam: the
  Radiance test container's log was deleted with the container. The benchmark below has it.

A synthetic benchmark fills in the gaps: one 1024-token answer to a coding prompt (tg) and one
12K-token prompt (pp), one request each, thinking on. It is a different load from the exam, so
compare its rows with each other, not with the charts:

| model | engine | tg tok/s | pp tok/s |
|---|---|---|---|
| Qwen4-35B-A3B | Radiance 2.6.0, lookup table on NVMe | **203** | **9,632** |
| Inkling-2-Mini | Radiance 2.6.0 | **223** | 6,233 |
| Qwen4-35B-A3B | llama.cpp b12977 | 97 | 2,929 |
| Qwen3.8-27B | Radiance 2.6.0 | 91 | 2,930 |

Qwen3.8-27B on llama.cpp b12977 isn't in it yet.

## Where does Qwen4-35B-A3B land?

At 42 on both engines, level with Qwen3.8 on Radiance. On llama.cpp it was the slowest to finish:
6h08m, 14 tasks at the cap. On Radiance it took 5h04m with 10 at the cap, an hour less. It writes and
checks more per task than the others: 1.07M tokens on llama.cpp and 1.25M over 590 turns on
Radiance, the most of any run. The two engines agree on 26 of 30 tasks; each solved two the other
missed. On `strat20`,
the random subset I dropped, it led Qwen3.8 by 8 points, 6 of them on tasks outside my domain (FEAL
cryptanalysis, DNA primer design, COBOL).

### Why did Qwen4 need the NVMe on Radiance?

Radiance 2.6.0 serves Qwen4, but 19 GiB of its 40.5 GiB model file is a lookup table: every token
reads a few rows from it, at random places, with direct I/O, so no cache helps. My models sit on hard
drives. From there it generated 30 tok/s, a third of llama.cpp's speed, so I stopped the first run
after 4 tasks.

llama.cpp has the same table, 10.7 GiB in its quant, and avoids the problem only because I load it into
RAM at startup; read lazily from the same drives, it generated 23 tok/s. Radiance can keep its table
in RAM too, but asks for about 26 GiB free (the table, 3 GiB of other host buffers and a 4 GiB
margin), more than this 30 GiB machine has. With the table copied to the NVMe drive it generates 203
tok/s, twice llama.cpp, in the benchmark above, and the exam run above used that setup. Radiance's
process held 3.9-4.1 GiB of RAM for the whole run, with no restarts.

## How does Inkling-2-Mini do?

38/64, 19 of 30 tasks, and the fastest run: 4h30m, with a median of 3.9 minutes on the tasks it
solves. It's a mixture of experts from Thinking Machines that runs on Radiance 2.3.0 and later as a
14.4 GiB file. It works in many short turns, 635 over the run against 372-590 for the others. It
matches the top three on the medium tier; the gap is the hard tier, 1 of 5 against 2-3.

## What did each model solve?

Columns: Qwen3.8 llama.cpp, Qwen3.8 Radiance, Qwen4 llama.cpp, Qwen4 Radiance, Inkling Radiance.

| task | tier | 3.8 llama | 3.8 Rad | Qwen4 llama | Qwen4 Rad | Inkling |
|---|---|---|---|---|---|---|
| `fix-git` | easy | ✅ | ✅ | ✅ | ✅ | ✅ |
| `build-cython-ext` | medium | · | · | · | · | · |
| `build-pov-ray` | medium | · | · | · | · | · |
| `code-from-image` | medium | ✅ | ✅ | · | ✅ | ✅ |
| `compile-compcert` | medium | · | · | · | · | · |
| `constraints-scheduling` | medium | ✅ | ✅ | ✅ | ✅ | ✅ |
| `crack-7z-hash` | medium | ✅ | ✅ | ✅ | ✅ | ✅ |
| `custom-memory-heap-crash` | medium | · | · | · | · | · |
| `db-wal-recovery` | medium | ✅ | ✅ | ✅ | ✅ | · |
| `extract-elf` | medium | ✅ | · | ✅ | · | · |
| `git-multibranch` | medium | ✅ | ✅ | ✅ | · | ✅ |
| `headless-terminal` | medium | ✅ | ✅ | · | ✅ | ✅ |
| `hf-model-inference` | medium | ✅ | ✅ | ✅ | ✅ | ✅ |
| `kv-store-grpc` | medium | ✅ | ✅ | ✅ | ✅ | ✅ |
| `large-scale-text-editing` | medium | ✅ | ✅ | ✅ | ✅ | ✅ |
| `log-summary-date-ranges` | medium | ✅ | ✅ | ✅ | ✅ | ✅ |
| `mailman` | medium | · | · | · | · | ✅ |
| `multi-source-data-merger` | medium | ✅ | ✅ | ✅ | ✅ | ✅ |
| `nginx-request-logging` | medium | ✅ | ✅ | ✅ | ✅ | ✅ |
| `openssl-selfsigned-cert` | medium | ✅ | ✅ | ✅ | ✅ | ✅ |
| `qemu-startup` | medium | · | · | · | · | · |
| `regex-log` | medium | ✅ | ✅ | ✅ | ✅ | ✅ |
| `sqlite-db-truncate` | medium | ✅ | · | ✅ | ✅ | ✅ |
| `sqlite-with-gcov` | medium | ✅ | ✅ | ✅ | ✅ | ✅ |
| `vulnerable-secret` | medium | ✅ | ✅ | ✅ | ✅ | ✅ |
| `cancel-async-tasks` | hard | · | ✅ | ✅ | ✅ | · |
| `configure-git-webserver` | hard | ✅ | ✅ | ✅ | ✅ | · |
| `fix-code-vulnerability` | hard | ✅ | ✅ | ✅ | ✅ | ✅ |
| `torch-pipeline-parallelism` | hard | · | · | · | · | · |
| `video-processing` | hard | · | · | · | · | · |

## Qwen 3.8 27B Q4 quants on llama.cpp vs Radiance

Same model, same tasks, same day. The quants differ: UD-Q4_K_XL on llama.cpp (5.12 bits per weight),
IQ4R on Radiance (4.79).

| Qwen3.8-27B | llama.cpp b12977 | Radiance 2.2.0 |
|---|---|---|
| score /64 | **43** | **42** |
| easy / medium / hard | 1/1, 18/24, 2/5 | 1/1, 16/24, 3/5 |
| tasks solved | 21/30 | 20/30 |
| hit the 20-minute cap | 9 | 8 |
| runtime | 4h58m | **4h39m** |
| tg / pp | 53 / 757 tok/s | **90 / 2310 tok/s** |
| agent turns, all tasks | 372 | 444 |
| tokens generated, all tasks | 0.62M | 0.83M |

The two runs agree on 27 of 30 tasks. Radiance finished only 6% sooner: much of a task's time is
builds and tests in its container, a task at the cap takes 20 minutes on any engine, and Radiance
spent its speed on 19% more turns and 34% more tokens rather than on finishing early. The speed is
something I feel in daily use, and this exam mostly doesn't measure it. I'm keeping Radiance for
Qwen3.8.

## Caveats

- **One attempt per model.** A 1-2 point gap is not a ranking.
- **Qwen3.8 on Radiance's speed comes from its `strat20` run**, the same agent on different tasks.
- **Qwen4 on Radiance ran on my live server**, which also serves my Hermes agent; it was idle during
  the run, so the run had the GPU to itself.

## What's next

- Qwen3.8-27B on llama.cpp b12977 in the synthetic benchmark.
- A second run of the top three, to measure the noise.
