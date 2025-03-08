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



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", required=True)
    ap.add_argument("--out", default="notebooks")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(exist_ok=True)
    for name, nb in (("nb01_benchmark_base.ipynb", nb01(args.commit)),):
        (out / name).write_text(json.dumps(nb, indent=1) + "\n", encoding="utf-8")
        print("wrote", out / name)


if __name__ == "__main__":
    main()
