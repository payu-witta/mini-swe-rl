from mswe.env import STOP, Episode
from mswe.sandbox import run_batch


class ChatTokens:
    def __init__(self, tok):
        self.tok = tok
        self.end = tok.convert_tokens_to_ids("<|im_end|>")
        assert self.end != tok.unk_token_id, "expected a ChatML tokenizer"

    def prompt(self, messages):
        return list(self.tok.apply_chat_template(messages, add_generation_prompt=True, tokenize=True))

    def turn(self, obs):
        return self.tok.encode(f"\n<|im_start|>user\n{obs}<|im_end|>\n<|im_start|>assistant\n", add_special_tokens=False)


def rollout(tasks, generate, tok, max_turns=8, max_tokens=1024, max_len=8192, mode="multi", feedback="full",
            grade_writes=False, workers=None, example=True):
    ct = ChatTokens(tok)
    eps = [Episode(t, max_turns, mode, feedback, example) for t in tasks]
    ids = [ct.prompt(e.messages()) for e in eps]
    mask = [[0] * len(x) for x in ids]
    while True:
        for i, e in enumerate(eps):
            if not e.done and max_len - len(ids[i]) < 128:
                e.finish("context")
        active = [i for i, e in enumerate(eps) if not e.done]
        if not active:
            break
        outs = generate([ids[i] for i in active], [min(max_tokens, max_len - len(ids[i])) for i in active])
        need_tests = []
        for i, (text, toks, reason) in zip(active, outs):
            toks = list(toks)
            ids[i] += toks
            mask[i] += [1] * len(toks)
            if not toks or toks[-1] != ct.end:
                ids[i].append(ct.end)
                mask[i].append(0)
            e = eps[i]
            kind = e.act(text)
            e.turns[-1].update(n_tokens=len(toks), truncated=reason == "length")
            if kind == "run_tests" and not e.done:
                need_tests.append(i)
        results = dict(zip(need_tests, run_batch([eps[i].test_job() for i in need_tests], workers))) if need_tests else {}
        for i in active:
            if not eps[i].done:
                obs = ct.turn(eps[i].observe(results.get(i)))
                ids[i] += obs
                mask[i] += [0] * len(obs)
    hidden = run_batch([e.test_job(hidden=True) for e in eps], workers)
    visible = run_batch([e.test_job() for e in eps], workers)
    if grade_writes:
        _grade_writes(eps, workers)
    return [dict(record(e, h, v), ids=x, mask=m) for e, h, v, x, m in zip(eps, hidden, visible, ids, mask)]


def _grade_writes(eps, workers):
    jobs, where = [], []
    for e in eps:
        for t in e.turns:
            if t["action"] == "write":
                jobs.append(dict(code=t["code"], tests=e.task["hidden"], atol=e.task["atol"], timeout=e.task["timeout"]))
                where.append(t)
    for t, r in zip(where, run_batch(jobs, workers)):
        t["hidden_ok"] = r["passed"] == r["total"] and r["load_error"] is None


def solved(result):
    return result["load_error"] is None and result["total"] > 0 and result["passed"] == result["total"]


def record(e, hidden, visible):
    t = e.task
    acts = [x["action"] for x in e.turns]
    return {
        "task_id": t["id"], "source": t["source"], "split": t["split"], "family": t["bug"]["family"],
        "solved": solved(hidden), "hidden_passed": hidden["passed"], "hidden_total": hidden["total"],
        "visible_solved": solved(visible), "submitted": e.submitted, "end_reason": e.end_reason,
        "n_turns": len(e.turns), "n_tests": acts.count("run_tests"), "n_writes": acts.count("write"),
        "n_invalid": acts.count("invalid"), "gen_tokens": sum(x.get("n_tokens", 0) for x in e.turns),
        "unchanged": e.code == t["buggy"], "final_code": e.code, "turns": e.turns
    }


def engine(model, max_len=8192, gpu_mem=0.85, lora_rank=None, seed=0):
    from vllm import LLM
    kw = dict(model=model, dtype="bfloat16", max_model_len=max_len, gpu_memory_utilization=gpu_mem, seed=seed,
              enable_prefix_caching=True)
    if lora_rank:
        kw.update(enable_lora=True, max_lora_rank=lora_rank, max_loras=1)
    return LLM(**kw)


def sampler(llm, temperature=1.0, top_p=1.0, lora=None):
    from vllm import SamplingParams
    from vllm.inputs import TokensPrompt

    def generate(prompts, max_tokens):
        params = [SamplingParams(temperature=temperature, top_p=top_p, max_tokens=m, stop=STOP, include_stop_str_in_output=True)
                  for m in max_tokens]
        outs = llm.generate([TokensPrompt(prompt_token_ids=p) for p in prompts], params, lora_request=lora, use_tqdm=False)
        return [(o.outputs[0].text, o.outputs[0].token_ids, o.outputs[0].finish_reason) for o in outs]
    return generate


def lora_request(path, step):
    from vllm.lora.request import LoRARequest
    return LoRARequest(f"policy-{step}", step + 1, path)
