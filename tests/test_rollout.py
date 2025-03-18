from mswe.rollout import rollout
from tests.test_env import FIX, TASK


class CharTok:
    special = ["<|im_start|>", "<|im_end|>"]
    unk_token_id = -1

    def convert_tokens_to_ids(self, s):
        return 1000 + self.special.index(s)

    def encode(self, text, add_special_tokens=False):
        out, i = [], 0
        while i < len(text):
            for j, s in enumerate(self.special):
                if text.startswith(s, i):
                    out.append(1000 + j)
                    i += len(s)
                    break
            else:
                out.append(ord(text[i]))
                i += 1
        return out

    def decode(self, ids):
        return "".join(self.special[i - 1000] if i >= 1000 else chr(i) for i in ids)

    def apply_chat_template(self, messages, add_generation_prompt=True, tokenize=True):
        text = "".join(f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in messages)
        return self.encode(text + "<|im_start|>assistant\n")


def scripted(replies, tok):
    calls = {"n": 0}

    def generate(prompts, max_tokens):
        out = []
        for p in prompts:
            text = replies[calls["n"] % len(replies)]
            ids = tok.encode(text)[:max_tokens[0]]
            done = len(ids) == len(tok.encode(text))
            out.append((tok.decode(ids), ids + ([1001] if done else []), "stop" if done else "length"))
        calls["n"] += 1
        return out
    return generate


def test_test_write_test_submit_solves():
    tok = CharTok()
    eps = rollout([TASK], scripted(["<run_tests/>", FIX, "<run_tests/>", "<submit/>"], tok), tok, max_turns=8)
    e = eps[0]
    assert e["solved"] and e["submitted"] and e["visible_solved"]
    assert (e["n_turns"], e["n_tests"], e["n_writes"]) == (4, 2, 1)
    assert "Test 1 FAILED" in e["turns"][0]["obs"]
    assert "2 passed, 0 failed" in e["turns"][2]["obs"]


def test_mask_covers_exactly_the_generated_tokens():
    tok = CharTok()
    replies = ["<run_tests/>", FIX, "<submit/>"]
    e = rollout([TASK], scripted(replies, tok), tok)[0]
    gen = [i for i, m in zip(e["ids"], e["mask"]) if m]
    assert tok.decode(gen) == "".join(r + "<|im_end|>" for r in replies)
    assert len(e["ids"]) == len(e["mask"])
    assert e["ids"][-1] == 1001


def test_unfixed_episode_fails_and_runs_out():
    tok = CharTok()
    e = rollout([TASK], scripted(["<run_tests/>"], tok), tok, max_turns=3)[0]
    assert not e["solved"] and e["unchanged"] and e["end_reason"] == "max_turns"
    assert e["hidden_passed"] == 1 and e["hidden_total"] == 5


def test_truncated_reply_gets_closed_and_flagged():
    tok = CharTok()
    e = rollout([TASK], scripted(["x" * 50], tok), tok, max_turns=1, max_tokens=10)[0]
    assert e["turns"][0]["truncated"] and e["n_invalid"] == 1
    assert e["ids"][-1] == 1001 and e["mask"][-1] == 0


def test_context_limit_ends_episode():
    tok = CharTok()
    prompt_len = len(tok.apply_chat_template([]))
    e = rollout([TASK], scripted(["<run_tests/>"], tok), tok, max_len=prompt_len + 100)[0]
    assert e["end_reason"] == "context" and e["n_turns"] == 0


def test_grade_writes_marks_each_write():
    tok = CharTok()
    bad = "<write>\n```python\ndef f(x):\n    return x\n```\n</write>"
    e = rollout([TASK], scripted([bad, FIX, "<submit/>"], tok), tok, grade_writes=True)[0]
    assert [t.get("hidden_ok") for t in e["turns"]] == [False, True, None]


def test_example_option_reaches_the_prompt():
    tok = CharTok()
    full, bare = [tok.decode(rollout([TASK], scripted(["<submit/>"], tok), tok, example=x)[0]["ids"]) for x in (True, False)]
    assert "Example of one reply:" in full and "Example of one reply:" not in bare
    assert bare.count("<|im_start|>system") == 1 and "You have at most 8 actions" in bare


def test_many_episodes_in_lockstep():
    tok = CharTok()
    eps = rollout([TASK] * 6, scripted([FIX, "<submit/>"], tok), tok)
    assert all(e["solved"] for e in eps)
