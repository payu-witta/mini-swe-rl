import random
import statistics

import pytest
import torch

from mswe.policy import TARGETS, batches, collate, per_token, token_logprobs
from mswe.train_grpo import advantages, reward, task_batch


def test_advantages_zero_for_uniform_groups():
    adv = advantages([1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0], 4)
    assert adv[:8] == [0.0] * 8
    assert adv[8] > 0 and all(a < 0 for a in adv[9:])
    assert abs(sum(adv[8:])) < 1e-9


def test_advantages_scaled_and_unscaled():
    assert advantages([1, 0], 2) == [1.0, -1.0]
    assert advantages([1, 0], 2, scale=False) == [0.5, -0.5]


def test_advantages_without_floor_match_the_outcome_only_formula():
    rng = random.Random(0)
    rewards = [float(rng.random() < 0.3) for _ in range(800)]
    old = []
    for i in range(0, 800, 8):
        g = rewards[i:i + 8]
        mean, std = sum(g) / 8, statistics.pstdev(g)
        old += [0.0 if std == 0 else (r - mean) / std for r in g]
    assert any(old) and advantages(rewards, 8) == old


def test_reward_solved_ignores_submit_and_turns():
    ep = {"solved": True, "submitted": False, "n_turns": 8}
    assert reward(ep, "solved", 8) == 1.0
    assert reward({**ep, "solved": False, "submitted": True}, "solved", 8) == 0.0


def test_reward_submit_pays_only_solved_and_submitted():
    ep = {"solved": True, "submitted": True, "n_turns": 8}
    assert reward(ep, "submit", 8) == 1.0
    assert reward({**ep, "n_turns": 2}, "submit", 8) == pytest.approx(1.12)
    assert reward({**ep, "submitted": False}, "submit", 8) == 0.0
    assert reward({**ep, "solved": False, "n_turns": 1}, "submit", 8) == 0.0


def test_floor_leaves_mixed_groups_and_damps_all_paid_groups():
    floor = 7 ** 0.5 / 8
    mixed = [1.12, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    assert advantages(mixed, 8, floor=floor) == advantages(mixed, 8)
    one = [1.0] + [0.0] * 7
    assert advantages(one, 8, floor=floor) == pytest.approx(advantages(one, 8))
    paid = [1.12, 1.12, 1.1, 1.1, 1.0, 1.0, 1.0, 1.0]
    adv = advantages(paid, 8, floor=floor)
    assert adv == pytest.approx([(r - 1.055) / floor for r in paid])
    assert adv[0] > adv[2] > 0 > adv[4] and max(map(abs, adv)) < 0.2
    assert advantages([0.0] * 8, 8, floor=floor) == [0.0] * 8
    assert advantages([1.06] * 8, 8, floor=floor) == [0.0] * 8


def test_task_batch_covers_each_epoch_once():
    tasks = list(range(10))
    seen = [x for s in range(5) for x in task_batch(tasks, s, 4, seed=1)]
    assert sorted(seen[:10]) == tasks and sorted(seen[10:20]) == tasks
    assert task_batch(tasks, 3, 4, 1) == task_batch(tasks, 3, 4, 1)
    assert seen[:10] != seen[10:20]


def test_batches_respect_token_budget():
    lengths = [5, 100, 7, 60, 30, 30, 99]
    out = batches(lengths, 120)
    assert sorted(i for b in out for i in b) == list(range(len(lengths)))
    for b in out:
        assert len(b) == 1 or max(lengths[i] for i in b) * len(b) <= 120


@pytest.fixture(scope="module")
def tiny():
    from peft import LoraConfig, get_peft_model
    from transformers import Qwen2Config, Qwen2ForCausalLM
    torch.manual_seed(0)
    cfg = Qwen2Config(vocab_size=97, hidden_size=32, intermediate_size=64, num_hidden_layers=2, num_attention_heads=4,
                      num_key_value_heads=2, max_position_embeddings=128)
    model = Qwen2ForCausalLM(cfg)
    model = get_peft_model(model, LoraConfig(r=4, lora_alpha=8, target_modules=TARGETS, init_lora_weights=False))
    return model


def test_token_logprobs_match_full_logits(tiny):
    seqs = [([3, 5, 7, 9, 11, 13], [0, 0, 1, 1, 0, 1]), ([2, 4, 6], [0, 1, 1])]
    ids, attn, mask = collate(seqs, "cpu")
    logp, ent, sel = token_logprobs(tiny, ids, attn, mask, chunk=2)
    ref = []
    for x, m in seqs:
        lp = torch.log_softmax(tiny(input_ids=torch.tensor([x])).logits[0].float(), -1)
        ref += [lp[t - 1, x[t]] for t in range(1, len(x)) if m[t]]
    assert torch.allclose(logp, torch.stack(ref), atol=1e-5)
    assert logp.shape == ent.shape and (ent > 0).all()
    assert per_token(torch.tensor([1.0, -2.0]), sel).tolist() == [1.0, 1.0, 1.0, -2.0, -2.0]


def test_policy_gradient_only_touches_lora(tiny):
    ids, attn, mask = collate([([3, 5, 7, 9], [0, 1, 1, 1])], "cpu")
    tiny.zero_grad()
    logp, _, _ = token_logprobs(tiny, ids, attn, mask)
    (-logp.sum()).backward()
    grads = {n: p.grad for n, p in tiny.named_parameters() if p.grad is not None}
    assert grads and all("lora_" in n for n in grads)
