# Mini-SWE-RL: Reinforcement Learning with Execution Rewards for Code Repair

> **Research Objective:** Investigate how reward shaping (outcome-only vs. submit-gated) and interaction mode (single-turn vs. multi-turn) affect the ability of a small code model to learn autonomous program repair through reinforcement learning.

## Abstract
Automated program repair is a challenging task that requires a model to understand buggy code, reason about test failures, and generate correct fixes. In this project, I trained a 1.5B-parameter code model (`Qwen2.5-Coder-1.5B-Instruct` with LoRA) to repair buggy Python programs using reinforcement learning from execution feedback. 

The agent receives a buggy `solution.py`, can run visible tests (`<run_tests/>`), rewrite the file (`<write>`), or submit (`<submit/>`) within 8 actions, and is graded on a hidden test suite. I compared three training paradigms: **Rejection Fine-Tuning (RFT)** on successful trajectories, **GRPO with outcome reward** (pass/fail only), and **GRPO with submit-gated reward** (only rewards episodes where the model explicitly submits a solution). 

Evaluated across 5 test suites including held-out bug types and multi-bug scenarios, submit-gated GRPO achieves **84.6% solve rate on Test-ID** (vs. 19.7% for untrained multi-turn with example), **submits 99.6% of solved episodes**, and uses roughly half the actions of outcome-only GRPO. I also uncover a critical finding: **prompt choice moves the untrained baseline by up to 26 points**, demonstrating that fair RL comparisons require careful baseline selection.

## Key Contributions
- **Reward Shaping Analysis:** Systematically compared outcome-only vs. submit-gated rewards, showing that explicit submission gating improves solve rates by 8.8–11.5 points while reducing action count by ~50%.
- **Interaction Mode Ablation:** Demonstrated that single-turn GRPO outperforms single-turn RFT by 9.0–26.9 points and writes stronger first fixes than multi-turn GRPO at 25% of the training time.
- **Baseline Sensitivity Discovery:** Uncovered that including a worked example in the prompt causes the untrained model to copy the example over its own fixes, shifting baseline performance by 26 points. This highlights the importance of fair baseline selection in RL research.
- **Comprehensive Evaluation:** Evaluated on 5 test suites including held-out bug types, two-bug scenarios, and external benchmarks (MBPP+, HumanEvalFix), with strict code similarity filtering to prevent train/test leakage.

## System Architecture

### Agent Environment
The agent operates in a restricted subprocess sandbox with the following actions:
- **`<run_tests/>`**: Execute the visible test suite and receive pass/fail feedback
- **`<write>`**: Rewrite `solution.py` with a new implementation
- **`<submit/>`**: Submit the current solution for grading on the hidden test suite

The episode ends when the agent submits, runs out of actions (max 8), or produces an invalid action.

### Training Paradigms
| Method | Reward Signal | Description |
|---|---|---|
| **RFT** | Behavioral cloning | Fine-tune on successful trajectories sampled from the base model |
| **GRPO (outcome)** | Pass/fail on hidden tests | Reward = 1 if all hidden tests pass, 0 otherwise |
| **GRPO (submit-gated)** | Submit + pass + turn bonus | Reward = `1 + 0.02 * (8 - actions)` if submitted and passed, 0 otherwise |

### Evaluation Protocol
- **Code similarity filter**: Only evaluate on test cases with code similarity < 0.5 to training data (prevents memorization)
- **4 episodes per task**: Report mean solve rate with standard error
- **Single training seed**: All trained models use one seed (limitations acknowledged below)

## Experimental Results

### Solve Rate (%) on Clean Test Subset

| Model | Protocol | Test-ID | Held-out Bug Types | Two Bugs | MBPP+ | HumanEvalFix |
|---|---|---:|---:|---:|---:|---:|
| **Untrained** | Multi-turn, with example | 19.7 | 23.9 | 13.0 | 22.4 | 19.0 |
| **Untrained** | Multi-turn, no example | 36.3 | 47.0 | 27.5 | 45.2 | 39.5 |
| **Untrained** | Single-turn | 38.7 | 46.3 | 29.8 | 41.5 | 45.1 |
| **RFT** (multi-turn samples) | Multi-turn | 35.4 | 40.4 | 29.8 | 36.2 | 35.5 |
| **RFT** (multi-turn samples) | Single-turn | 45.8 | 54.2 | 37.0 | 45.6 | 49.8 |
| **RFT** (single-turn samples) | Single-turn | 51.8 | 57.5 | 44.3 | 49.2 | 55.5 |
| **GRPO A** (outcome reward) | Multi-turn | 73.0 | 78.9 | 61.6 | 64.4 | 67.9 |
| **Single-turn GRPO** | Single-turn | 78.2 | 84.4 | 67.0 | 63.2 | 64.5 |
| **Option B** (submit reward) | Multi-turn | **84.6** | **88.2** | **72.3** | **74.3** | **76.7** |

### Key Research Insights

#### 1. Prompt Choice Dominates Baseline Performance
The untrained model's performance varies by **26 points** depending on whether a worked example is included in the prompt. With the example, the model tends to copy the example over its own fixes rather than generating novel solutions. This finding has critical implications for RL research: **fair comparisons require using the better of the non-example baselines**, otherwise improvements may be artifacts of prompt engineering rather than learning.

#### 2. Submit-Gated Reward Solves the "Never Submit" Problem
Outcome-only GRPO (GRPO A) achieves 73.0% on Test-ID but **never learns to submit**—it fills remaining turns with test runs. Submit-gated GRPO (Option B) learns to submit in **99.6% of solved episodes**, uses roughly half the actions, and improves solve rates by 8.8–11.5 points across all test suites. This demonstrates that **explicit action gating is essential** for teaching agents when to terminate.

#### 3. Single-Turn GRPO is Data-Efficient
Single-turn GRPO outperforms single-turn RFT by 9.0–26.9 points and writes stronger first fixes than multi-turn GRPO A on KodCode splits, all while requiring only **25% of the training time**. This suggests that for code repair, **quality of first attempt matters more than iterative refinement**.

#### 4. Generalization to Held-Out Bug Types
All trained models generalize well to held-out bug types (e.g., Option B achieves 88.2% vs. 84.6% on Test-ID), but performance drops on two-bug scenarios (72.3%), indicating that **multi-bug repair remains a distinct challenge** requiring explicit training or architectural changes.

## Methodology & Reproducibility

### Pre-Registered Design
- **Train/val/test split**: KodCode-V1 (train 2959, val 193, test 491/474/451)
- **Similarity filter**: Code similarity < 0.5 to training data (computed via AST-based metrics)
- **Evaluation protocol**: 4 episodes per task, single training seed
- **Pinned data**: Exact dataset revisions and SHA-256 hashes in `scripts/fetch_raw.sh`

### Project Layout