# Mini-SWE-RL

Reinforcement learning with execution rewards for a small program-repair agent.

A 1.5B code model (`Qwen/Qwen2.5-Coder-1.5B-Instruct` with a LoRA adapter) receives a buggy `solution.py`, runs visible tests (`<run_tests/>`), rewrites the file (`<write>`), or submits (`<submit/>`) within 8 actions, and is graded on a hidden test suite. Single-turn mode (`--mode single`) allows one reply containing the fixed file.

## Layout

mswe/
- prompts and episode state machine (`env.py`), restricted test subprocess (`sandbox.py`), AST bug injection (`mutate.py`), lockstep vLLM rollouts (`rollout.py`), LoRA policy utilities (`policy.py`), GRPO and SFT trainers (`train_grpo.py`, `train_sft.py`), and evaluation (`evaluate.py`)

scripts/
- dataset fetching (`fetch_raw.sh`), benchmark build and verification (`build_benchmark.py`, `verify_benchmark.py`), analysis and reporting (`analyze.py`, `headline.py`, `trajectories.py`, `figures.py`), and Colab notebook generator (`make_notebooks.py`)

notebooks/
- generated Colab L4 notebooks `nb01_benchmark_base.ipynb` through `nb09_grpo_submit_seed1.ipynb`

results/
- analysis outputs (`summary.json`, `similarity.jsonl`, `headline.md`, `tables.md`, `trajectories.md`) and figures (`figures/`)

tests/
- unit tests (no GPU or benchmark files needed, 97 pass on Windows with 1 POSIX `SIGALRM` test skipped)

`requirements.txt` lists direct dependencies and `requirements-colab.txt` pins the full Colab GPU environment.

## Setup

Python 3.10+. With uv:

```
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python -r requirements.txt
```

On Windows, use `.venv/Scripts/python.exe`. Tests, analysis, figures, and notebook generation run on CPU without vLLM. Training, sampling, and evaluation need a CUDA GPU and vLLM, with Hugging Face weights cached under `HF_HOME`.

## Run

Run commands from the repository root.

| step | command |
|---|---|
| tests | `python -m pytest -q -p no:cacheprovider` |
| fetch raw data | `bash scripts/fetch_raw.sh data/raw` |
| build benchmark | `python -m scripts.build_benchmark --raw data/raw --out data/benchmark` |
| verify benchmark | `python -m scripts.verify_benchmark --dir data/benchmark` |
| GRPO (outcome reward) | `python -m mswe.train_grpo --out runs/grpo/multi_s0 --steps 100` |
| GRPO (submit reward) | `python -m mswe.train_grpo --out runs/grpo/submit_s0 --steps 100 --reward submit` |
| GRPO (single-turn) | `python -m mswe.train_grpo --out runs/grpo/single_s0 --steps 100 --mode single` |
| RFT sampling | `python -m mswe.evaluate --name base_single_t1 --out runs/samples --tasks data/benchmark/train.jsonl --k 4 --temperature 1.0 --top-p 1.0 --save-tokens solved --mode single` |
| RFT training | `python -m mswe.train_sft --data runs/samples/base_single_t1/train.tokens.jsonl --out runs/sft/rft_single_s0` |
| evaluate | `python -m mswe.evaluate --name grpo_submit_s0 --adapter runs/grpo/submit_s0/adapter_step100 --out runs/eval --tasks data/benchmark/val.jsonl data/benchmark/test_id.jsonl data/benchmark/test_heldout_ops.jsonl data/benchmark/test_multi.jsonl data/benchmark/mbppplus.jsonl data/benchmark/humanevalfix.jsonl --k 4 --grade-writes` |
| analysis | `python -m scripts.analyze --eval runs/eval --bench data/benchmark --models <models...> --out results/summary.json --similarity results/similarity.jsonl > results/tables.md` |
| headline, episodes, figures | `python -m scripts.headline`, `python -m scripts.trajectories --eval runs/eval`, `python -m scripts.figures --runs runs/grpo` |
| Colab notebooks | `python scripts/make_notebooks.py --commit <commit> --out notebooks` |

Outputs go to `runs/` and raw datasets to `data/raw/`, both gitignored. The benchmark was built on Linux (the sandbox enforces memory and per-test timeouts on POSIX only). GRPO trains for 100 steps of 16 tasks x 8 episodes and resumes from 10-step checkpoints in `--out`. `--reward submit` pays only solved and submitted episodes (`1 + 0.02 * (8 - actions)`) with a group std floor of `sqrt(7)/8`. Evaluation skips finished task files on restart and supports `--mode single`, `--no-example`, and `--feedback counts`. Pass `--model Qwen/Qwen2.5-Coder-7B-Instruct` to RFT sampling for the 7B distillation control.

For Colab runs, archive a commit (`git archive --format=tar.gz -o mswe_<commit>.tar.gz <commit>`), upload it to `MyDrive/mini-swe-rl/repo/`, and run the generated notebooks on an L4 runtime. Stages use marker files so `Run all` resumes cleanly after disconnects.

## Results

Solve rate (%) on the clean test subset (code similarity to train below 0.5, listed in `results/similarity.jsonl`), 4 episodes per task, 1 training seed per trained model. Intervals, all-task and strict subsets, paired tests, and representative episodes are in `results/headline.md`, `results/tables.md`, `results/trajectories.md`, and `results/figures/`.

| model | protocol | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix |
|---|---|---|---|---|---|---|
| untrained | multi-turn, with example | 19.7 | 23.9 | 13.0 | 22.4 | 19.0 |
| untrained | multi-turn, no example | 36.3 | 47.0 | 27.5 | 45.2 | 39.5 |
| untrained | single-turn | 38.7 | 46.3 | 29.8 | 41.5 | 45.1 |
| RFT (multi-turn samples) | multi-turn | 35.4 | 40.4 | 29.8 | 36.2 | 35.5 |
| RFT (multi-turn samples) | single-turn | 45.8 | 54.2 | 37.0 | 45.6 | 49.8 |
| RFT (single-turn samples) | single-turn | 51.8 | 57.5 | 44.3 | 49.2 | 55.5 |
| GRPO A (outcome reward) | multi-turn | 73.0 | 78.9 | 61.6 | 64.4 | 67.9 |
| Single-turn GRPO | single-turn | 78.2 | 84.4 | 67.0 | 63.2 | 64.5 |
| Option B (submit reward) | multi-turn | 84.6 | 88.2 | 72.3 | 74.3 | 76.7 |

Key findings and limits:
- Prompt choice moves the untrained model by up to 26 points (the example reply causes it to copy the example over its own fixes), so fair comparisons use the better of the two other untrained rows per file.
- Outcome-only GRPO beats the fairest untrained baseline by 19 to 34 points but never submits and fills remaining turns with test runs. Submit-gated GRPO submits 99.6% of solved episodes, uses roughly half the actions, and adds 8.8 to 11.5 points over GRPO A across all five test files.
- Single-turn GRPO beats single-turn RFT by 9.0 to 26.9 points and writes stronger first fixes than GRPO A on the KodCode splits at a quarter of the training time.
- Every trained model is a single seed (additional seeds in `nb07` were not run, a second Option B seed in `nb09` stopped at step 33 of 100, and the 7B distillation evaluation in `nb08` stopped after 2 of 6 files). Later ablations also reused the same test files, and `--reward submit` bundles the submit gate, turn bonus, and std floor without separate ablations.

## Data and models

| what | source | terms |
|---|---|---|
| KodCode | KodCode/KodCode-V1 (train 2959, val 193, test 491/474/451) | CC BY-NC 4.0, attribution required, no task data shipped |
| MBPP+ | evalplus/mbppplus (283 tasks) | Apache-2.0 (built on MBPP, CC BY 4.0) |
| HumanEvalFix | bigcode/humanevalpack + evalplus/humanevalplus (134 tasks) | MIT / Apache-2.0 |
| Policy and teacher | Qwen/Qwen2.5-Coder-1.5B-Instruct, 7B-Instruct | Apache-2.0 |

Exact dataset revisions and SHA-256 hashes are pinned in `scripts/fetch_raw.sh`.
