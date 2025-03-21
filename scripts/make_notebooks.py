import argparse
import json
from pathlib import Path

MOUNT = """
from google.colab import drive, userdata
import os
drive.mount('/content/drive')
try:
    os.environ['HF_TOKEN'] = userdata.get('HF_TOKEN')
except Exception:
    print('HF_TOKEN not set, the models are public so the run continues')
"""

ENV = """
%%writefile /content/colab_env.sh
export D=/content/drive/MyDrive/mini-swe-rl
export R=/content/repo
export B=/content/repo/data/benchmark
export COMMIT={commit}
export RUN={run}
export M=$D/runs/$RUN/markers
export LOGS=/content/logs
export HF_HOME=/content/hf_cache
export HF_HUB_CACHE=$HF_HOME/hub
export XDG_CACHE_HOME=/content/cache
export TRITON_CACHE_DIR=/content/cache/triton
export TORCHINDUCTOR_CACHE_DIR=/content/cache/torchinductor
export VLLM_CACHE_ROOT=/content/cache/vllm
export VLLM_NO_USAGE_STATS=1
export DO_NOT_TRACK=1
export TMPDIR=/content/tmp
export TOKENIZERS_PARALLELISM=false
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export PYTHONUNBUFFERED=1
export PATH=/content/venv/bin:$PATH
export PYTHONPATH=
export PYTHONNOUSERSITE=1
mkdir -p $HF_HUB_CACHE $TRITON_CACHE_DIR $TORCHINDUCTOR_CACHE_DIR $VLLM_CACHE_ROOT $TMPDIR $LOGS $D/logs $M
cd $R 2>/dev/null || true

GPU_GB=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -n 1 | awk '{{print int($1 / 1024)}}')
if [ "$GPU_GB" -ge 70 ]; then GPU_MEM=0.3; MICRO=16384
elif [ "$GPU_GB" -ge 38 ]; then GPU_MEM=0.4; MICRO=12288
else GPU_MEM=0.45; MICRO=6144; fi

stamp() {{ date -u +%FT%TZ; }}

mark() {{
    echo "$(stamp) $2" > $M/$1.ok
    echo "marker $1.ok: $2"
}}

live() {{
    local log=$LOGS/$1.log drive=$D/logs/${{RUN}}_$1.log
    if [ ! -f $log ] && [ -f $drive ]; then cp $drive $log; fi
    touch $log
    # a log held open on Drive only syncs when the cell ends
    ( while sleep 60; do cp $log $drive || true; done ) > /dev/null 2>&1 &
    trap "kill $!; cp $log $drive" EXIT
}}

gpu_free() {{
    local used i
    for i in $(seq 30); do
        used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -n 1)
        if [ "$used" -lt 2000 ]; then return 0; fi
        sleep 2
    done
    echo "the GPU still holds $used MiB"
    return 1
}}
"""

SETUP = """
%%bash
source /content/colab_env.sh
set -eo pipefail
run() {
    trap 'echo "error: exit $? at line $LINENO: $BASH_COMMAND"' ERR
    echo "[$(stamp)] s0_setup start, commit $COMMIT"
    TAR=$D/repo/mswe_$COMMIT.tar.gz
    [ -s $TAR ] || { echo "$TAR is not on Drive"; exit 1; }
    # gzip gets SIGPIPE when get-tar-commit-id stops reading
    ID=$(gzip -dc $TAR | git get-tar-commit-id || true)
    case $ID in
        $COMMIT*) echo "code is commit $ID" ;;
        *) echo "the tarball holds commit ${ID:-unknown}, the notebook expects $COMMIT"; exit 1 ;;
    esac
    if [ "$(cat $R/.commit 2>/dev/null)" != "$COMMIT" ]; then
        rm -rf $R
        mkdir -p $R
        tar -C $R -xzf $TAR
        echo $COMMIT > $R/.commit
    fi
    cd $R
    if [ ! -f /content/venv/.ok ]; then
        rm -rf /content/venv
        pip install -q uv
        uv venv -q /content/venv --python 3.12.3
        uv pip install -q --python /content/venv/bin/python --no-deps -r requirements-colab.txt
        touch /content/venv/.ok
    fi
    [ "$(which python)" = /content/venv/bin/python ] || { echo "python is $(which python), not the venv"; exit 1; }
    V=$(python -c "import torch, transformers, peft, vllm; print(torch.__version__, torch.cuda.is_available(), transformers.__version__, peft.__version__, vllm.__version__)" | tail -n 1)
    [ "$V" = "2.9.0+cu128 True 4.57.6 0.18.1 0.11.2" ] || { echo "unexpected versions: $V"; exit 1; }
    if [ -s $D/data/benchmark/MANIFEST.sha256 ]; then
        mkdir -p $B
        cp $D/data/benchmark/* $B/
        (cd $B && sha256sum -c --quiet MANIFEST.sha256) || { echo "the benchmark on Drive does not match its manifest"; exit 1; }
        echo "benchmark copied and hash-checked"
    fi
    python -m pytest -q -p no:cacheprovider > $LOGS/pytest.txt 2>&1 || { tail -n 30 $LOGS/pytest.txt; exit 1; }
    PT=$(grep -E "[0-9]+ passed" $LOGS/pytest.txt | tail -n 1)
    GPU=$(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -n 1)
    df -h /content | tail -n 1
    mark s0_setup "commit $COMMIT, $GPU, $(nproc) CPUs, $(free -g | awk '/^Mem:/ {print $2}') GB RAM, versions $V, pytest: $PT"
}
live s0_setup
run 2>&1 | tee -a $LOGS/s0_setup.log
"""

STAGE = """
%%bash
source /content/colab_env.sh
set -eo pipefail
if [ -f $M/{name}.ok ]; then echo "{name} passed earlier: $(cat $M/{name}.ok)"; exit 0; fi
for s in {needs}; do [ -f $M/$s.ok ] || {{ echo "error: $s has not passed yet, run its cell first"; exit 1; }}; done
run() {{
    trap 'echo "error: exit $? at line $LINENO: $BASH_COMMAND"' ERR
    echo "[$(stamp)] {name} start, commit $COMMIT, gpu $GPU_GB GB"
{body}
}}
live {name}
run 2>&1 | tee -a $LOGS/{name}.log
"""

DONE = """
from google.colab import drive
import time
m = '/content/drive/MyDrive/mini-swe-rl/runs/{run}/markers'
lines = [s + ': ' + open(f'{{m}}/{{s}}.ok').read().strip() for s in {stages}]
lines.append(time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + ' all stages passed')
with open(f'{{m}}/done.ok', 'w') as f:
    f.write('\\n'.join(lines) + '\\n')
print('\\n'.join(lines))
drive.flush_and_unmount()
print('DONE: you can disconnect and delete the runtime')
"""

EVAL_FILES = "$B/val.jsonl $B/test_id.jsonl $B/test_heldout_ops.jsonl $B/test_multi.jsonl $B/mbppplus.jsonl $B/humanevalfix.jsonl"


def cell(kind, text):
    src = text.strip("\n").splitlines(keepends=True)
    if kind == "markdown":
        return {"cell_type": "markdown", "metadata": {}, "source": src}
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": src}


def indent(body):
    return "\n".join("    " + line if line.strip() else line for line in body.strip("\n").splitlines())


def notebook(commit, run, title, intro, stages):
    cells = [cell("markdown", f"# {title}\n\n{intro}"), cell("code", MOUNT), cell("code", ENV.format(commit=commit, run=run)),
             cell("markdown", "## s0_setup (every session, about 4 min)"), cell("code", SETUP)]
    prev = []
    for name, heading, body in stages:
        cells.append(cell("markdown", f"## {name}: {heading}"))
        cells.append(cell("code", STAGE.format(name=name, needs=" ".join(prev), body=indent(body))))
        prev.append(name)
    names = ["s0_setup"] + [s[0] for s in stages]
    cells += [cell("markdown", "## Done"), cell("code", DONE.format(run=run, stages=names))]
    meta = {"accelerator": "GPU", "colab": {"provenance": [], "machine_shape": "hm", "gpuType": "L4"},
            "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}}
    return {"cells": cells, "metadata": meta, "nbformat": 4, "nbformat_minor": 0}


def nb01(commit):
    build = """
if [ -s $D/data/benchmark/MANIFEST.sha256 ]; then
    echo "the benchmark is already on Drive"
else
    bash scripts/fetch_raw.sh /content/raw
    rm -rf /content/bench
    python -m scripts.build_benchmark --raw /content/raw --out /content/bench
    python -m scripts.verify_benchmark --dir /content/bench
    (cd /content/bench && sha256sum *.jsonl > MANIFEST.sha256)
    mkdir -p $D/data/benchmark $B
    cp /content/bench/* $D/data/benchmark/
    cp /content/bench/* $B/
fi
(cd $B && sha256sum -c --quiet MANIFEST.sha256)
S=$(python -c "import json; d = json.load(open('$B/summary.json'))['files']; print(', '.join(f'{k} {v[\\"tasks\\"]}' for k, v in d.items()))")
mark s1_build "tasks: $S"
"""
    smoke = """
gpu_free
S=/content/smoke
rm -rf $S /content/smoke_eval
A="--out $S --tasks-per-step 4 --group 4 --eval-every 1 --eval-limit 8 --save-every 1 --keep-every 2 --max-turns 6 --gpu-mem $GPU_MEM --micro-tokens $MICRO"
python -m mswe.train_grpo $A --steps 2
python -m mswe.train_grpo $A --steps 4
python -c "import json; s = [json.loads(l)['step'] for l in open('$S/metrics.jsonl')]; assert s == [1, 2, 3, 4], s; print('resume ok', s)"
python -m mswe.evaluate --adapter $S/adapter_step4 --tasks $B/val.jsonl --limit 8 --k 1 --name smoke --out /content/smoke_eval --gpu-mem 0.5
mkdir -p $D/runs/$RUN/smoke
cp $S/metrics.jsonl $S/val.jsonl $S/samples.jsonl $D/runs/$RUN/smoke/
cp /content/smoke_eval/smoke/val.jsonl $D/runs/$RUN/smoke/eval_val.jsonl
mark s2_smoke "4 GRPO steps with a resume after step 2, then evaluate.py with the step 4 adapter"
"""
    timing = """
gpu_free
T=/content/timing
rm -rf $T
python -m mswe.train_grpo --out $T --steps 3 --eval-every 1000 --save-every 1000 --keep-every 1000 --gpu-mem $GPU_MEM --micro-tokens $MICRO
mkdir -p $D/runs/$RUN/timing
cp $T/metrics.jsonl $D/runs/$RUN/timing/
L=$(tail -n 1 $T/metrics.jsonl)
mark s3_timing "full-size step (16 tasks x 8): $L"
"""
    stages = [("s1_build", "build and verify the benchmark (first session only, about 15 min, CPU)", build),
              ("s2_smoke", "GRPO smoke test with a resume, and evaluate.py on an adapter (about 10 min)", smoke),
              ("s3_timing", "three full-size GRPO steps to time the main run (about 15 min)", timing),
              ("s4_base", "evaluate Qwen2.5-Coder-1.5B-Instruct on every held-out file, k=4 (about 30 min)",
               evaluate("s4_base", "base"))]
    intro = ("Builds and verifies the repair benchmark, smoke-tests GRPO training with a kill-and-resume, times a full-size "
             "step, and evaluates the untrained 1.5B model.\n\nRuntime: L4 (the same GPU type as the other notebooks). "
             "Use Run all. Finished stages are skipped through marker files, so after a disconnect reconnect and "
             "use Run all again.\n\nIt only writes under `MyDrive/mini-swe-rl` and on the runtime's local disk.")
    return notebook(commit, "nb01", "nb01: benchmark, smoke test and base model", intro, stages)


def evaluate(stage, name, adapter=None, flags=""):
    source = f" --adapter {adapter}" if adapter else ""
    return """
gpu_free
python -m mswe.evaluate --name %s%s --out $D/runs/eval --tasks %s --k 4 --grade-writes%s
mark %s "$(tail -n 6 $D/runs/eval/%s/summary.jsonl | tr '\\n' ' ')"
""" % (name, source, EVAL_FILES, flags, stage, name)


def grpo(stage, run, flags=""):
    return """
gpu_free
G=$D/runs/grpo/%s
if [ ! -f $G/ckpt/state.pt ] && [ -f $G/metrics.jsonl ] && [ $(wc -l < $G/metrics.jsonl) -ge 10 ]; then
    echo "error: $G logs $(wc -l < $G/metrics.jsonl) steps but has no checkpoint, so a restart would wipe them"
    exit 1
fi
python -m mswe.train_grpo --out $G --steps 100 --gpu-mem $GPU_MEM --micro-tokens $MICRO%s
[ -d $G/adapter_step100 ] || { echo "error: $G/adapter_step100 is missing"; exit 1; }
V=$(python -c "import json; print(', '.join(f'step {r[\\"step\\"]} {r[\\"solve\\"]:.3f}' for r in map(json.loads, open('$G/val.jsonl'))))")
mark %s "val solve: $V"
""" % (run, flags, stage)


def nb02(commit):
    stages = [("s1_grpo", "GRPO, multi-turn, seed 0, 100 steps of 16 tasks x 8 (about 7 h, resumes from the last "
               "10-step checkpoint)", grpo("s1_grpo", "multi_s0")),
              ("s2_eval", "evaluate the step 100 adapter on every held-out file, k=4 (about 2.5 h)",
               evaluate("s2_eval", "grpo_multi_s0", "$D/runs/grpo/multi_s0/adapter_step100"))]
    intro = ("Trains Qwen2.5-Coder-1.5B-Instruct with multi-turn GRPO on the repair benchmark for 100 steps, then evaluates "
             "the final adapter on every held-out file.\n\nRuntime: L4. Use Run all. It can run at the same time as nb03 in "
             "a second session. Checkpoints go to Drive every 10 steps, so after a disconnect reconnect and use Run all "
             "again to resume.\n\nIt only writes under `MyDrive/mini-swe-rl` and on the runtime's local disk.")
    return notebook(commit, "nb02", "nb02: GRPO run", intro, stages)


def sample(stage, name, flags=""):
    return """
gpu_free
rm -rf /content/shards
mkdir -p /content/shards
split -l 500 -d --additional-suffix=.jsonl $B/train.jsonl /content/shards/train_
S=$D/runs/samples/%s
python -m mswe.evaluate --name %s --out $D/runs/samples --tasks /content/shards/train_*.jsonl --k 4 --temperature 1.0 --top-p 1.0 --save-tokens solved%s
N=$(python -c "import glob, json; eps = [json.loads(l) for p in sorted(glob.glob('$S/train_??.jsonl')) for l in open(p)]; ok = {e['task_id'] for e in eps if e['solved']}; print(len(eps), 'episodes, solve', round(sum(e['solved'] for e in eps) / len(eps), 4), 'with', len(ok), 'tasks solved at least once')")
mark %s "$N"
""" % (name, name, flags, stage)


def sft(stage, run, samples):
    return """
gpu_free
O=$D/runs/sft/%s
python -m mswe.train_sft --data $D/runs/samples/%s/train_??.tokens.jsonl --out $O --micro-tokens $MICRO
C=$(python -c "import json; c = json.load(open('$O/config.json')); print(c['examples'], 'episodes from', c['tasks'], 'tasks')")
mark %s "$C, last step $(tail -n 1 $O/metrics.jsonl)"
""" % (run, samples, stage)


def nb03(commit):
    timing = """
gpu_free
if python -m mswe.evaluate --model Qwen/Qwen2.5-Coder-7B-Instruct --name timing_7b --out $D/runs/eval --tasks $B/val.jsonl --limit 64 --k 4 --gpu-mem 0.9 --grade-writes; then
    mark s1_teacher_timing "$(tail -n 1 $D/runs/eval/timing_7b/summary.jsonl)"
else
    mark s1_teacher_timing "failed with exit $?, see the log, the RFT stages do not need it"
fi
"""
    stages = [("s1_teacher_timing", "time Qwen2.5-Coder-7B-Instruct on the first 64 val tasks, k=4 (about 20 min)", timing),
              ("s2_rft_sample", "sample the base 1.5B 4 times per training task at T=1.0 and keep the solved episodes "
               "(about 4 h, 6 resumable shards)", sample("s2_rft_sample", "base_t1")),
              ("s3_rft_train", "fine-tune a LoRA on up to 2 solved episodes per task, 2 epochs (about 1 h)",
               sft("s3_rft_train", "rft_s0", "base_t1")),
              ("s4_rft_eval", "evaluate the RFT adapter on every held-out file, k=4 (about 2.5 h)",
               evaluate("s4_rft_eval", "rft_s0", "$D/runs/sft/rft_s0/adapter"))]
    intro = ("Times the 7B teacher on a slice of val, then builds the rejection-sampling fine-tuning (RFT) baseline: the base "
             "1.5B samples 4 episodes per training task (11,836 episodes, close to the 12,800 that 100 GRPO steps sample), "
             "a LoRA is fine-tuned on its solved episodes, and the result is evaluated on every held-out file.\n\n"
             "Runtime: L4. Use Run all. It can run at the same time as nb02 in a second session. Finished stages and "
             "finished shards are skipped, so after a disconnect reconnect and use Run all again.\n\n"
             "It only writes under `MyDrive/mini-swe-rl` and on the runtime's local disk.")
    return notebook(commit, "nb03", "nb03: 7B timing and RFT baseline", intro, stages)


def nb04(commit):
    stages = [("s1_grpo", "GRPO with the submit reward, multi-turn, seed 0, 100 steps of 16 tasks x 8 (about 6 h, resumes "
               "from the last 10-step checkpoint)", grpo("s1_grpo", "submit_s0", " --reward submit")),
              ("s2_eval", "evaluate the step 100 adapter on every held-out file, k=4 (about 2 h)",
               evaluate("s2_eval", "grpo_submit_s0", "$D/runs/grpo/submit_s0/adapter_step100"))]
    intro = ("Repeats the GRPO run of nb02 with a different reward: an episode is paid only when it is solved and ends "
             "with a submit, with a small bonus for every unused action. Seed, steps and all other settings are those of "
             "nb02. The final adapter is then evaluated on every held-out file.\n\nRuntime: L4. Use Run all. Checkpoints "
             "go to Drive every 10 steps, so after a disconnect reconnect and use Run all again to resume.\n\n"
             "It only writes under `MyDrive/mini-swe-rl` and on the runtime's local disk.")
    return notebook(commit, "nb04", "nb04: GRPO run with the submit reward", intro, stages)


def nb05(commit):
    single = " --mode single"
    multi = "$D/runs/grpo/multi_s0/adapter_step100"
    stages = [("s1_base_single", "evaluate the untrained 1.5B with the single-turn prompt on every held-out file, k=4 "
               "(about 35 min)", evaluate("s1_base_single", "base_single", flags=single)),
              ("s2_rft_single", "evaluate the RFT adapter of nb03 with the single-turn prompt (about 35 min)",
               evaluate("s2_rft_single", "rft_s0_single", "$D/runs/sft/rft_s0/adapter", single)),
              ("s3_grpo_multi_single", "evaluate the GRPO adapter of nb02 with the single-turn prompt (about 35 min)",
               evaluate("s3_grpo_multi_single", "grpo_multi_s0_single", multi, single)),
              ("s4_grpo_single", "GRPO with single-turn episodes, seed 0, 100 steps of 16 tasks x 8 (about 2.5 h, resumes "
               "from the last 10-step checkpoint)", grpo("s4_grpo_single", "single_s0", single)),
              ("s5_grpo_single_eval", "evaluate the single-turn GRPO adapter with the single-turn prompt (about 35 min)",
               evaluate("s5_grpo_single_eval", "grpo_single_s0", "$D/runs/grpo/single_s0/adapter_step100", single)),
              ("s6_counts", "evaluate the GRPO adapter of nb02 in multi-turn mode with test feedback reduced to pass and "
               "fail counts (about 1.5 h)", evaluate("s6_counts", "grpo_multi_s0_counts", multi, " --feedback counts"))]
    intro = ("Fair baselines and ablations for the finished runs. The untrained model, the RFT adapter and the GRPO "
             "adapter of nb02 are evaluated with a single-turn prompt that contains no example function. GRPO is trained "
             "once more with single-turn episodes (same seed and settings as nb02) and evaluated the same way. Last, the "
             "GRPO adapter of nb02 is evaluated in multi-turn mode with test feedback reduced to pass and fail counts.\n\n"
             "Runtime: L4. Use Run all. It needs the adapters of nb02 and nb03 on Drive and can run at the same time as "
             "nb04 in a second session. Finished stages and finished evaluation files are skipped, and the training stage "
             "resumes from its last checkpoint, so after a disconnect reconnect and use Run all again.\n\n"
             "It only writes under `MyDrive/mini-swe-rl` and on the runtime's local disk.")
    return notebook(commit, "nb05", "nb05: single-turn baselines, single-turn GRPO and counts-only feedback", intro, stages)


def nb06(commit):
    flag = " --no-example"
    stages = [("s1_base_noexample", "evaluate the untrained 1.5B in multi-turn mode with the system prompt that has no "
               "example reply, on every held-out file, k=4 (about 2.75 h)",
               evaluate("s1_base_noexample", "base_noexample", flags=flag)),
              ("s2_grpo_noexample", "evaluate the GRPO adapter of nb02 the same way (about 1.5 h)",
               evaluate("s2_grpo_noexample", "grpo_multi_s0_noexample", "$D/runs/grpo/multi_s0/adapter_step100", flag))]
    intro = ("Control for the multi-turn prompt. The untrained model and the GRPO adapter of nb02 are evaluated in "
             "multi-turn mode with the system prompt from which the example reply is removed. Everything else is the "
             "standard evaluation.\n\nRuntime: L4. Use Run all. It needs the adapter of nb02 on Drive. Finished stages "
             "and finished evaluation files are skipped, so after a disconnect reconnect and use Run all again.\n\n"
             "It only writes under `MyDrive/mini-swe-rl` and on the runtime's local disk.")
    return notebook(commit, "nb06", "nb06: multi-turn prompt without the example", intro, stages)


def nb07(commit):
    single = " --mode single"
    stages = []
    for n, seed in ((1, 1), (3, 2)):
        train, test = f"s{n}_grpo_single_s{seed}", f"s{n + 1}_grpo_single_s{seed}_eval"
        stages += [(train, f"GRPO with single-turn episodes, seed {seed}, 100 steps of 16 tasks x 8 (about 1.5 h, resumes "
                    "from the last 10-step checkpoint)", grpo(train, f"single_s{seed}", f"{single} --seed {seed}")),
                   (test, f"evaluate the seed {seed} adapter with the single-turn prompt on every held-out file, k=4 "
                    "(about 20 min)",
                    evaluate(test, f"grpo_single_s{seed}", f"$D/runs/grpo/single_s{seed}/adapter_step100", single))]
    intro = ("Two more seeds of the single-turn GRPO run of nb05. Each run is identical to it except for the seed, and each "
             "step 100 adapter is evaluated with the single-turn prompt on every held-out file.\n\nRuntime: L4. Use Run "
             "all. Finished stages and finished evaluation files are skipped, and training resumes from its last "
             "checkpoint, so after a disconnect reconnect and use Run all again.\n\n"
             "It only writes under `MyDrive/mini-swe-rl` and on the runtime's local disk.")
    return notebook(commit, "nb07", "nb07: two more seeds of single-turn GRPO", intro, stages)


def nb08(commit):
    single = " --mode single"
    teacher = " --model Qwen/Qwen2.5-Coder-7B-Instruct --gpu-mem 0.9" + single
    stages = [("s1_rft_single_sample", "sample the base 1.5B 4 times per training task with the single-turn prompt at T=1.0 "
               "and keep the solved episodes (about 50 min, 6 resumable shards)",
               sample("s1_rft_single_sample", "base_single_t1", single)),
              ("s2_rft_single_train", "fine-tune a LoRA on up to 2 solved episodes per task, 2 epochs (about 1 h)",
               sft("s2_rft_single_train", "rft_single_s0", "base_single_t1")),
              ("s3_rft_single_eval", "evaluate that adapter with the single-turn prompt on every held-out file, k=4 "
               "(about 30 min)", evaluate("s3_rft_single_eval", "rft_single_s0", "$D/runs/sft/rft_single_s0/adapter", single)),
              ("s4_teacher_sample", "sample Qwen2.5-Coder-7B-Instruct the same way and keep the solved episodes "
               "(about 1.7 h, 6 resumable shards)", sample("s4_teacher_sample", "teacher7b_single_t1", teacher)),
              ("s5_distill_train", "fine-tune a LoRA on the 1.5B on up to 2 solved teacher episodes per task, 2 epochs "
               "(about 1.3 h)", sft("s5_distill_train", "distill7b_single_s0", "teacher7b_single_t1")),
              ("s6_distill_eval", "evaluate that adapter with the single-turn prompt on every held-out file, k=4 "
               "(about 30 min)",
               evaluate("s6_distill_eval", "distill7b_single_s0", "$D/runs/sft/distill7b_single_s0/adapter", single))]
    intro = ("Two supervised controls under the single-turn prompt, built with the recipe of nb03. First rejection-sampling "
             "fine-tuning: the base 1.5B samples the training tasks, and a LoRA is fine-tuned on its solved episodes. Then "
             "distillation: Qwen2.5-Coder-7B-Instruct samples the same tasks, and a LoRA on the 1.5B is fine-tuned on the "
             "teacher's solved episodes. Both adapters are evaluated with the single-turn prompt on every held-out "
             "file.\n\nRuntime: L4. Use Run all. Finished stages, finished shards and finished evaluation files are "
             "skipped. A fine-tuning stage that was interrupted starts again from its first step.\n\n"
             "It only writes under `MyDrive/mini-swe-rl` and on the runtime's local disk.")
    return notebook(commit, "nb08", "nb08: single-turn RFT and distillation from the 7B model", intro, stages)


def nb09(commit):
    stages = [("s1_grpo_submit_s1", "GRPO with the submit reward, multi-turn, seed 1, 100 steps of 16 tasks x 8 (about 3.7 h, "
               "resumes from the last 10-step checkpoint)", grpo("s1_grpo_submit_s1", "submit_s1", " --reward submit --seed 1")),
              ("s2_grpo_submit_s1_eval", "evaluate the step 100 adapter on every held-out file, k=4 (about 35 min)",
               evaluate("s2_grpo_submit_s1_eval", "grpo_submit_s1", "$D/runs/grpo/submit_s1/adapter_step100"))]
    intro = ("A second seed of the GRPO run with the submit reward of nb04. The run is identical to it except for the seed, "
             "and the step 100 adapter is evaluated on every held-out file exactly as in nb04.\n\nRuntime: L4. Use Run all. "
             "Checkpoints go to Drive every 10 steps, so after a disconnect reconnect and use Run all again to resume.\n\n"
             "It only writes under `MyDrive/mini-swe-rl` and on the runtime's local disk.")
    return notebook(commit, "nb09", "nb09: second seed of the GRPO run with the submit reward", intro, stages)



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", required=True)
    ap.add_argument("--out", default="notebooks")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(exist_ok=True)
    for name, nb in (("nb01_benchmark_base.ipynb", nb01(args.commit)),
                     ("nb02_grpo.ipynb", nb02(args.commit)),
                     ("nb03_rft.ipynb", nb03(args.commit)),
                     ("nb04_grpo_submit.ipynb", nb04(args.commit)),
                     ("nb05_baselines_ablations.ipynb", nb05(args.commit)),
                     ("nb06_noexample_prompt.ipynb", nb06(args.commit)),
                     ("nb07_single_turn_seeds.ipynb", nb07(args.commit)),
                     ("nb08_single_turn_sft_controls.ipynb", nb08(args.commit)),
                     ("nb09_grpo_submit_seed1.ipynb", nb09(args.commit))):
        (out / name).write_text(json.dumps(nb, indent=1) + "\n", encoding="utf-8")
        print("wrote", out / name)


if __name__ == "__main__":
    main()
