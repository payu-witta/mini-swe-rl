import torch
from torch.utils.checkpoint import checkpoint

TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]


def load_policy(name, rank=32, alpha=64, adapter=None, device="cuda", trainable=True):
    from peft import LoraConfig, PeftModel, get_peft_model
    from transformers import AutoModelForCausalLM
    model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.bfloat16, attn_implementation="sdpa").to(device)
    model.config.use_cache = False
    if adapter:
        model = PeftModel.from_pretrained(model, adapter, is_trainable=trainable)
    else:
        cfg = LoraConfig(r=rank, lora_alpha=alpha, lora_dropout=0.0, target_modules=TARGETS, task_type="CAUSAL_LM")
        model = get_peft_model(model, cfg)
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    return model


def batches(lengths, max_tokens):
    order = sorted(range(len(lengths)), key=lambda i: lengths[i])
    out, cur = [], []
    for i in order:
        if cur and lengths[i] * (len(cur) + 1) > max_tokens:
            out.append(cur)
            cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return out


def collate(seqs, device):
    n, width = len(seqs), max(len(ids) for ids, _ in seqs)
    ids = torch.zeros(n, width, dtype=torch.long)
    attn = torch.zeros(n, width, dtype=torch.long)
    mask = torch.zeros(n, width, dtype=torch.bool)
    for i, (x, m) in enumerate(seqs):
        ids[i, :len(x)] = torch.tensor(x)
        attn[i, :len(x)] = 1
        mask[i, :len(m)] = torch.tensor(m, dtype=torch.bool)
    return ids.to(device), attn.to(device), mask.to(device)


def _chunk(head, h, tgt):
    logits = head(h).float()
    lse = torch.logsumexp(logits, -1)
    logp = logits.gather(-1, tgt[:, None]).squeeze(-1) - lse
    ent = lse - (torch.softmax(logits, -1) * logits).sum(-1)
    return logp, ent.detach()


def token_logprobs(model, ids, attn, mask, chunk=2048):
    base = model.get_base_model()
    hidden = base.model(input_ids=ids, attention_mask=attn).last_hidden_state
    sel = mask[:, 1:]
    h, tgt = hidden[:, :-1][sel], ids[:, 1:][sel]
    parts = [checkpoint(_chunk, base.lm_head, h[i:i + chunk], tgt[i:i + chunk], use_reentrant=False)
             for i in range(0, len(h), chunk)]
    return torch.cat([p[0] for p in parts]), torch.cat([p[1] for p in parts]), sel


def per_token(values, sel):
    return values[:, None].expand(-1, sel.shape[1])[sel]
