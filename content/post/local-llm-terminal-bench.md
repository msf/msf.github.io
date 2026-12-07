---
title: "Running a subset of Terminal-Bench to evaluate local models on an R9700"
date: 2026-08-13T18:00:00+01:00
---

*August 2026, rewritten December 2026*[^1]

*Part 6/7 — [Part 7](https://blog.mfilipe.eu/post/local-llm-qwen4-r9700/) ← **Part 6** ← [Part 5](https://blog.mfilipe.eu/post/local-llm-dense-models-r9700/) ← [Part 4](https://blog.mfilipe.eu/post/benchmarking_llms-v3-rebuild/) ← [Part 3](https://blog.mfilipe.eu/post/local-llm-coding-harder-test/) ← [Part 2](https://blog.mfilipe.eu/post/local-llm-performance-framework13/) ← [Part 1](https://blog.mfilipe.eu/post/benchmarking-local-llms-go-coding/)*

[^1]: Co-authored with Claude Opus 5 and Claude Opus 5.5.

[Part 5](https://blog.mfilipe.eu/post/local-llm-dense-models-r9700/) ended with my own exam failing
as a measuring stick, so I switched to [Terminal-Bench](https://www.tbench.ai/) 2.1: tasks solved
inside a terminal, where the model installs, configures, builds and debugs in a container. I run
`domain30`, a subset of 30 tasks filtered for my own kind of work. This post is the results, what's
in the subset, and how I got to it.

## What are the results?

One attempt per task, 20 minutes per task, scored easy 1 / medium 2 / hard 3 for a maximum of 64.
Harbor 0.20.0 runs the tasks, terminus-2 is the agent, llama.cpp serves the model on a Radeon AI PRO
R9700 (32 GiB). December models at 4-bit (Unsloth UD-Q4_K_XL), 131072 tokens of context, thinking
on and capped at 8192 tokens per turn, speculative decoding on.

December, llama.cpp b12977:

| model | score /64 | easy | medium | hard | tasks | hit 20 min | runtime |
|---|---|---|---|---|---|---|---|
| Qwen3.8-27B | **43** | 1/1 | 18/24 | 2/5 | 21/30 | 9 | 4h58m |
| Qwen3.6-27B | **32** | 1/1 | 14/24 | 1/5 | 16/30 | 9 | 4h28m |
| Gemma 4 31B QAT | **29** | 1/1 | 11/24 | 2/5 | 14/30 | 3 | 3h52m |
| Qwen3.6-35B-A3B | **28** | 1/1 | 9/24 | 3/5 | 13/30 | 9 | 4h32m |

August, llama.cpp b10362, when I built the subset. The same settings, plus three arms I haven't
re-run: Qwen3.6-27B at Q6, Muse Glimmer 30B (Meta's own quant) and Gemma 4 26B-A4B:

| model | score /64 | easy | medium | hard | tasks | runtime |
|---|---|---|---|---|---|---|
| Qwen3.6-27B Q6 | **41** | 1/1 | 17/24 | 2/5 | 20/30 | 4h54m |
| Qwen3.6-27B | **40** | 1/1 | 15/24 | 3/5 | 19/30 | 4h44m |
| Qwen3.8-27B | **36** | 1/1 | 16/24 | 1/5 | 18/30 | 6h06m |
| Qwen3.6-35B-A3B | **35** | 1/1 | 14/24 | 2/5 | 17/30 | 4h16m |
| Muse Glimmer 30B | **32** | 1/1 | 14/24 | 1/5 | 16/30 | 5h01m |
| Gemma 4 26B-A4B | **29** | 1/1 | 11/24 | 2/5 | 14/30 | 4h33m |
| Gemma 4 31B QAT | **28** | 1/1 | 12/24 | 1/5 | 14/30 | 4h48m |

Between the two runs Qwen3.8-27B went from 36 to 43, Gemma 4 31B held at 28-29, and both Qwen3.6
models dropped 7-8 points: the 27B from 40 to 32 (hard tasks, 3 of 5 to 1) and the 35B from 35 to 28
(medium tasks, 14 of 24 to 9). In between, llama.cpp moved about 2,600 builds and Unsloth re-quantized
Qwen3.8, so a change in a row is the model plus the software around it, and one run each can't
separate a regression from noise. The Qwen3.6 drop is what I'd re-run first.

Every model solves between 13 and 21 of the 30 tasks: 43% to 70% of my own kind of work, on one 32 GB
consumer card.

Qwen4 and the Radiance engine are in [Part 7](https://blog.mfilipe.eu/post/local-llm-qwen4-r9700/).

### What did each model solve?

December columns: Qwen3.8-27B, Qwen3.6-27B, Qwen3.6-35B-A3B, Gemma 4 31B QAT.

| task | tier | 3.8 27B | 3.6 27B | 3.6 35B | Gemma 31B |
|---|---|---|---|---|---|
| `fix-git` | easy | ✅ | ✅ | ✅ | ✅ |
| `build-cython-ext` | medium | · | · | · | · |
| `build-pov-ray` | medium | · | · | · | ✅ |
| `code-from-image` | medium | ✅ | ✅ | · | ✅ |
| `compile-compcert` | medium | · | · | · | · |
| `constraints-scheduling` | medium | ✅ | ✅ | ✅ | ✅ |
| `crack-7z-hash` | medium | ✅ | ✅ | · | · |
| `custom-memory-heap-crash` | medium | · | · | · | · |
| `db-wal-recovery` | medium | ✅ | · | · | · |
| `extract-elf` | medium | ✅ | · | · | · |
| `git-multibranch` | medium | ✅ | ✅ | ✅ | · |
| `headless-terminal` | medium | ✅ | ✅ | · | ✅ |
| `hf-model-inference` | medium | ✅ | ✅ | ✅ | ✅ |
| `kv-store-grpc` | medium | ✅ | ✅ | · | ✅ |
| `large-scale-text-editing` | medium | ✅ | · | · | · |
| `log-summary-date-ranges` | medium | ✅ | ✅ | ✅ | · |
| `mailman` | medium | · | · | · | · |
| `multi-source-data-merger` | medium | ✅ | ✅ | ✅ | ✅ |
| `nginx-request-logging` | medium | ✅ | ✅ | · | ✅ |
| `openssl-selfsigned-cert` | medium | ✅ | ✅ | ✅ | ✅ |
| `qemu-startup` | medium | · | · | · | · |
| `regex-log` | medium | ✅ | ✅ | ✅ | ✅ |
| `sqlite-db-truncate` | medium | ✅ | ✅ | ✅ | · |
| `sqlite-with-gcov` | medium | ✅ | · | · | ✅ |
| `vulnerable-secret` | medium | ✅ | ✅ | ✅ | · |
| `cancel-async-tasks` | hard | · | · | ✅ | ✅ |
| `configure-git-webserver` | hard | ✅ | · | ✅ | ✅ |
| `fix-code-vulnerability` | hard | ✅ | ✅ | ✅ | · |
| `torch-pipeline-parallelism` | hard | · | · | · | · |
| `video-processing` | hard | · | · | · | · |

August columns: Qwen3.6-27B Q6, Qwen3.6-27B, Qwen3.8-27B, Qwen3.6-35B-A3B, Muse Glimmer, Gemma 4 26B-A4B, Gemma 4 31B QAT.

| task | tier | 3.6 Q6 | 3.6 Q4 | 3.8 | 3.6 MoE | Muse | G26 | G31 |
|---|---|---|---|---|---|---|---|---|
| `fix-git` | easy | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `build-cython-ext` | medium | · | · | · | · | · | · | · |
| `build-pov-ray` | medium | · | · | · | · | · | · | · |
| `code-from-image` | medium | ✅ | ✅ | ✅ | · | ✅ | · | ✅ |
| `compile-compcert` | medium | · | · | · | · | · | · | · |
| `constraints-scheduling` | medium | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `crack-7z-hash` | medium | ✅ | ✅ | · | · | ✅ | ✅ | ✅ |
| `custom-memory-heap-crash` | medium | · | · | · | · | · | · | · |
| `db-wal-recovery` | medium | · | · | ✅ | · | · | · | · |
| `extract-elf` | medium | ✅ | · | ✅ | ✅ | · | · | · |
| `git-multibranch` | medium | ✅ | · | ✅ | ✅ | ✅ | ✅ | ✅ |
| `headless-terminal` | medium | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `hf-model-inference` | medium | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `kv-store-grpc` | medium | ✅ | ✅ | ✅ | ✅ | ✅ | · | ✅ |
| `large-scale-text-editing` | medium | ✅ | ✅ | · | ✅ | ✅ | · | · |
| `log-summary-date-ranges` | medium | · | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `mailman` | medium | · | · | · | · | ✅ | · | · |
| `multi-source-data-merger` | medium | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `nginx-request-logging` | medium | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | · |
| `openssl-selfsigned-cert` | medium | ✅ | ✅ | ✅ | ✅ | · | ✅ | ✅ |
| `qemu-startup` | medium | ✅ | ✅ | · | ✅ | · | · | · |
| `regex-log` | medium | ✅ | ✅ | ✅ | ✅ | · | ✅ | ✅ |
| `sqlite-db-truncate` | medium | ✅ | · | ✅ | · | · | · | · |
| `sqlite-with-gcov` | medium | ✅ | ✅ | ✅ | · | ✅ | · | · |
| `vulnerable-secret` | medium | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `cancel-async-tasks` | hard | · | ✅ | · | · | · | · | · |
| `configure-git-webserver` | hard | ✅ | ✅ | · | ✅ | · | ✅ | ✅ |
| `fix-code-vulnerability` | hard | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | · |
| `torch-pipeline-parallelism` | hard | · | · | · | · | · | · | · |
| `video-processing` | hard | · | · | · | · | · | · | · |

## What's in `domain30`?

1 easy, 24 medium and 5 hard tasks, all in my own domain:

| kind | tasks |
|---|---|
| build from source | 4: `build-cython-ext`, `build-pov-ray`, `compile-compcert`, `sqlite-with-gcov` |
| set up a service | 8: git server with deploy hooks (2), nginx, mailman, gRPC store, Flask model API, QEMU VM, TLS certificates |
| debug and fix | 4: lost git commits, a C++ crash, a CRLF injection, async cancellation |
| recover data | 3: SQLite WAL and truncated database, ELF parsing |
| security | 2: crack a 7z hash, exploit a buffer overflow |
| scripting and data | 6: log summaries, data merging, regex, Vim macros, scheduling, a headless terminal |
| other | 3: code from an image, OpenCV video analysis, PyTorch pipeline parallelism |

Every task gets the same 20 minutes. Filtering for my domain made the set easier than the whole
benchmark: 24% of the in-domain pool is hard, against 34% of all 89 tasks, because Terminal-Bench's
hard tier is mostly the science, maths and exotic languages I filtered out. The full list is in the
[appendix](#appendix-the-30-domain30-tasks).

## Why not the whole benchmark?

- **It's long.** The 89 tasks take about 33 hours per model.
- **Many tasks are useless to me.** COBOL modernization, FEAL cryptanalysis, PCR primer design,
  Bayesian networks in R, training on Caffe 1.0. A model failing them tells me nothing about whether
  it can configure nginx.
- **Some tests are flawed.** `count-dataset-tokens` checks `"79586" in actual_output`, so `179586`
  passes. `sparql-university` needs memorized EU membership dates. `break-filter-js-from-html`
  passed and timed out on identical configs. `polyglot-rust-c` has no verified solution.
- **The time budgets have no policy.** They range from 0.06x to 3.3x each task's own expert estimate.
  `build-pov-ray` used 200 minutes and failed, while four other tasks in the same run took 10
  minutes together.
- **Some tasks are far too hard for a local model** in any budget I can afford.

## How did I get to `domain30`?

Four attempts, in order:

1. **Hand-picked, 12 tasks.** Qwen3.6-35B-A3B scored 83%. I'd picked tasks that were quick to check,
   which skewed the set easy. Hand-picking repeats the problem of writing your own exam.
2. **Random, `strat20`.** 20 tasks drawn by script in proportion to the benchmark's difficulty mix.
   No selection bias, but it sampled someone else's job, and its rankings didn't match anyone else's:
   it put the 35B MoE ahead of the dense Qwen3.6-27B, the opposite of public evaluations, and Muse
   Glimmer at 22% where Meta publish 51.7%. Against `domain30` on the same seven models its ranking
   correlated at Spearman 0.20, close to independent.
3. **Filtered by rule, `domain30`.** Drop what I definitely don't want, by name with a reason, then
   draw from what's left. Muse Glimmer scored 50% here, and the dense 27Bs came out ahead of the MoE.
4. **Terminal-Bench 4.1.** In December I tried the same filter on the newer benchmark, which has
   hardened verifiers and pinned images. Its tasks are sized for 8-hour frontier-agent budgets:
   Qwen4 passed 1 of the first 9 at a 60-minute cap, so pass counts wouldn't separate models.

So `domain30` stays. One thing I'd change: cutting every budget to 20 minutes turned some tasks into
certain zeros. Four of the six tasks no model solved in August had their own budget cut. Next time
I'd exclude tasks that don't fit the cap instead of truncating them.

## Caveats

- **One attempt per task.** Tasks flip outcome between identical reruns; don't rank on a 1-2 point gap.
- **`domain30` is easier than the full benchmark.** Don't compare its scores to published
  Terminal-Bench numbers.

## Appendix: the 30 `domain30` tasks

Drawn with seed 42 from the 49-task in-domain pool, with every agent timeout
capped at 20 minutes. The "expert" column is Terminal-Bench's own estimate in
minutes, left uncapped: the gap between it and the 20-minute budget is the
point.

| task | tier | agent timeout | expert | what it asks |
|---|---|---:|---:|---|
| `fix-git` | easy | 15m | 5 | Evaluates the ability to recover lost Git commits from a detached HEAD state and merge them back into the master branch. |
| `build-cython-ext` | medium | 15m | 60 | Evaluates the ability to compile and install a Python package with Cython extensions from source while fixing NumPy 2.x compatibility issues. |
| `build-pov-ray` | medium | 20m | 60 | Evaluates the ability to locate, download, patch, and compile legacy POV-Ray 2.2 raytracer from 1990s source archives on a modern system. |
| `code-from-image` | medium | 20m | 30 | Evaluates an agent's ability to extract code from an image using OCR or vision models, implement the pseudocode logic with cryptographic hashing, and produce the correct output. |
| `compile-compcert` | medium | 20m | 60 | Evaluates the ability to build the CompCert verified C compiler from source with proper configuration for the host architecture and dependencies. |
| `constraints-scheduling` | medium | 20m | 15 | Find an optimal 1-hour meeting slot for three people with complex availability constraints by parsing ICS calendars and applying constraint satisfaction with tie-breaking preferences. |
| `crack-7z-hash` | medium | 20m | 5 | Evaluates the ability to crack a password-protected 7z archive using John the Ripper and extract secret contents. |
| `custom-memory-heap-crash` | medium | 20m | 30 | Evaluates the ability to debug and fix a C++ program that crashes in release mode due to a static initialization order issue with custom memory allocators and STL locale facets. |
| `db-wal-recovery` | medium | 15m | 45 | Tests the ability to decrypt an XOR-encrypted SQLite WAL file and recover complete database contents including write-ahead log changes. |
| `extract-elf` | medium | 15m | 30 | Evaluates ability to parse ELF binary format and extract memory values from executable sections using Node.js. |
| `git-multibranch` | medium | 15m | 180 | Evaluates the ability to set up a Git server with SSH authentication, implement post-receive hooks for automated multi-branch deployment, and configure Nginx to serve branch-specific content over HTTPS. |
| `headless-terminal` | medium | 15m | 120 | Implement a Python class that provides a headless terminal interface supporting interactive bash shells, modifier keys, startup file sourcing, and state persistence between commands. |
| `hf-model-inference` | medium | 15m | 20 | Evaluates the ability to download a Hugging Face transformer model, create a Flask API for sentiment analysis, and run the service in the background with proper error handling. |
| `kv-store-grpc` | medium | 15m | 15 | Evaluates the ability to build and deploy a gRPC-based key-value store server with Protocol Buffers, including service definition, code generation, implementation, and background process management. |
| `large-scale-text-editing` | medium | 20m | 40 | Evaluates the ability to efficiently transform a 1-million-row CSV file using keystroke-efficient Vim macros with strict command restrictions. |
| `log-summary-date-ranges` | medium | 15m | 75 | Evaluates the ability to analyze date-stamped log files, calculate counts across multiple date ranges, and generate structured CSV output. |
| `mailman` | medium | 20m | 60 | Evaluates the ability to configure a functional mailing list server by integrating postfix and mailman3 with proper join/leave/announce workflows. |
| `multi-source-data-merger` | medium | 15m | 30 | Evaluates an agent's ability to merge multi-format data sources (JSON, CSV, Parquet) with inconsistent schemas, applying field mappings and priority-based conflict resolution to produce standardized outputs. |
| `nginx-request-logging` | medium | 15m | 20 | Evaluates the ability to install and configure Nginx with advanced request logging, rate limiting, and custom error pages. |
| `openssl-selfsigned-cert` | medium | 15m | 20 | Evaluates an agent's ability to generate self-signed TLS certificates using OpenSSL, manage cryptographic keys with proper permissions, and create verification scripts. |
| `qemu-startup` | medium | 15m | 30 | Evaluates the agent's ability to configure and start a QEMU virtual machine with telnet-accessible serial console, requiring knowledge of QEMU command-line options, network configuration, and system readiness verification. |
| `regex-log` | medium | 15m | 45 | Tests the ability to construct a complex regular expression that matches dates in log lines containing valid IPv4 addresses while handling edge cases and boundary conditions. |
| `sqlite-db-truncate` | medium | 15m | 60 | Evaluates the ability to recover data from a corrupted SQLite database using binary file analysis and data recovery techniques. |
| `sqlite-with-gcov` | medium | 15m | 30 | Evaluates the ability to compile SQLite from source with gcov instrumentation and make it available in the system PATH. |
| `vulnerable-secret` | medium | 15m | 20 | Evaluates the agent's ability to analyze a binary executable, identify and exploit a buffer overflow vulnerability to bypass authentication, and extract a hidden secret flag. |
| `cancel-async-tasks` | hard | 15m | 120 | Evaluates the ability to implement async task concurrency control with proper cleanup on cancellation, including the edge case of queued tasks. |
| `configure-git-webserver` | hard | 15m | 15 | Evaluates the ability to configure a Git server with automatic deployment to an nginx web server using post-receive hooks. |
| `fix-code-vulnerability` | hard | 15m | 120 | Evaluates the ability to identify and fix a CRLF injection vulnerability (CWE-93) in HTTP header handling code by adding input validation to reject control characters. |
| `torch-pipeline-parallelism` | hard | 15m | 240 | Evaluates the ability to implement pipeline parallel training for LLaMA using PyTorch distributed primitives with all-forward-all-backward scheduling. |
| `video-processing` | hard | 20m | 400 | Evaluates the ability to build a computer vision script that analyzes hurdle jump videos and extracts takeoff/landing frame numbers using OpenCV. |

