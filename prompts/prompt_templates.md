# Exact Prompt Templates & Loss-Mask Specifications (`v4.2.0`)

This document publishes the exact user prompts, chat-template rendering rules, and QLoRA loss-mask boundaries used across the main evaluation matrix, controlled supervision-boundary ablation (`S0` vs. `S1`), and answer-only template-alignment control.

## 1. Primary Two-Part Evaluation Prompt (All 4 Models, 4 Free-Generation Conditions)

- **System prompt**: None (identical user prompt across all 4 models, rendered with each model's native chat template).
- **Qwen3.5 thinking toggle**: `enable_thinking=False` (renders an empty `<think>\n\n</think>\n\n` block so all four models share an equal 512-token generation budget).

```text
依据条文（整理材料）：{context_summary}

题目：{question_stem}

候选答案（只选择其中一个完整文本）：{options_joined_by_semicolon}

先以理由：开头写最多3条简短依据，只引用给定条文和题干信息。
随后只输出一行最终答案，格式为答案：加一个完整候选文本。答案行仅出现一次，不添加解释。
```

## 2. QLoRA Training Template & `S0` vs. `S1` Loss-Mask Boundary

All `700` single-turn Chinese mango agronomy QA training sequences share the exact same tokenized input sequence (max sequence length `384`, `0` truncations across all 4 models):

```text
问题：{question}
答案：{answer}<eos>
```

| Arm | Masked Prefix (`labels = -100`) | Supervised Target Tokens | Supervised Tokens / Epoch (`Qwen3.5-4B`) |
|---|---|---|---|
| **Primary & `S0` (Control)** | `问题：{question}\n答案：` | `{answer}<eos>` | `34,805` |
| **`S1` (Ablation Arm)** | `问题：{question}\n` | `答案：{answer}<eos>` | `36,205` (`+2` tokens/item = `+1,400`/epoch) |

## 3. Zero-Retraining Answer-Only Alignment Controls (`v4.2.0`)

1. **`chat_answer_only`** (native chat template, two-part rationale requirement removed):
```text
依据条文（整理材料）：{context_summary}

题目：{question_stem}

候选答案（只选择其中一个完整文本）：{options_joined_by_semicolon}

只输出一行最终答案，格式为答案：加一个完整候选文本。答案行仅出现一次，不输出理由或解释。
```

2. **`raw_train_template`** (raw completion matching the training `问题：...\n答案：` boundary without chat wrappers):
```text
问题：依据条文（整理材料）：{context_summary}

题目：{question_stem}

候选答案（只选择其中一个完整文本）：{options_joined_by_semicolon}
请直接输出唯一正确的完整候选答案文本，不添加解释。
答案：
```

## 4. Exact S0 vs. S1 loss-mask boundary (`max_length = 384`; 0 truncations across all four models)

```python
# Exact S0 vs. S1 loss-mask boundary (max_length = 384, 0 truncations across all 4 models)
if serialization == "S0":
    prompt_ids = tokenizer(f"问题：{row['q']}\n答案：", add_special_tokens=False)["input_ids"]
    answer_ids = tokenizer(row["a"] + tokenizer.eos_token, add_special_tokens=False)["input_ids"]
else:  # S1: identical input_ids; only the two "答案：" tokens are unmasked into loss
    prompt_ids = tokenizer(f"问题：{row['q']}\n", add_special_tokens=False)["input_ids"]
    answer_ids = tokenizer("答案：" + row["a"] + tokenizer.eos_token, add_special_tokens=False)["input_ids"]

input_ids = (prompt_ids + answer_ids)[:384]
labels    = ([-100] * len(prompt_ids) + answer_ids)[:384]
attention_mask = [1] * len(input_ids)
```

---

## 5. `S2` Full 3-Token Delimiter Unmasking & Two-Step Closed-Set Option Scoring (`v4.7.0`)

- **`S0` vs. `S1` vs. `S2` Input-Identical Token Split (`700/700` identical `input_ids`)**:
  - `S0` (`0/3` delimiter tokens supervised): `labels = [-100] * len(tok("问题：" + q + "\n答案：")) + tok(a + eos)`
  - `S1` (`2/3` delimiter tokens supervised, `\n` masked): `labels = [-100] * len(tok("问题：" + q + "\n")) + tok("答案：" + a + eos)`
  - `S2` (`3/3` delimiter tokens supervised, full `\n答案：` unmasked): `labels = [-100] * len(tok("问题：" + q)) + tok("\n答案：" + a + eos)`
- **Step 4 Two-Step Closed-Set Option Scoring (`T = 0.0`)**:
  - Stage 1 generates an unconstrained rationale (`do_sample = False, max_new_tokens = 256`), strips from the first `r"答案[:：]"` match onward (`600`-char cap), appends `"\n答案："`, and selects `argmax_c (1 / |c_BPE|) * sum_{t=1}^{|c_BPE|} log P(c_t | prefix, c_{<t})`, where `|c_BPE|` is the candidate's exact BPE token count including `<eos>`.
