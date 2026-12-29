# Task #03 (v4.4.0): Deterministic Greedy (T = 0), 8 GB Edge Profiling, Two-Step Format Decoupling & Native Chat-Template Controls

- **Total verified runs**: `2,520` (`20` checkpoints/arms × `126` locked original Chinese mango standard items, `temperature = 0.0`)
- **Hardware**: Single 8 GB RTX 4060 Laptop GPU (uniform 4-bit NF4 inference across unfine-tuned Base and LoRA adapters)
- **Privacy**: All raw model generations and copyrighted standard text stripped; only structured scores, latency/token metrics, and anonymous IDs/hashes are archived.

| Checkpoint / Arm (`T = 0.0`) | Mode | Strict Acc (%) | Strict Parse (%) | 1-Newline Acc (%) | Two-Step Decoupled Acc (100% Parse; +ms) | Peak VRAM (GiB) | Median Latency (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `MiniCPM3-4B__base` | `two_part` | 65.87 | 96.03 | 65.87 | 66.67 (+449 ms) | 2.30 | 1001 |
| `MiniCPM3-4B__base_ao` | `chat_answer_only` | 66.67 | 96.03 | 66.67 | — | 2.30 | 928 |
| `MiniCPM3-4B__lr1e5_seed102_ao` | `chat_answer_only` | 66.67 | 96.03 | 66.67 | — | 2.41 | 1575 |
| `MiniCPM3-4B__lr2e4_seed102` | `two_part` | 55.56 | 90.48 | 55.56 | 69.05 (+611 ms) | 2.41 | 2184 |
| `MiniCPM3-4B__lr2e4_seed102_ao` | `chat_answer_only` | 53.97 | 89.68 | 53.97 | — | 2.41 | 1730 |
| `MiniCPM3-4B__lr2e4_seed2026_ao` | `chat_answer_only` | 53.17 | 87.30 | 53.17 | — | 2.41 | 1820 |
| `MiniCPM3-4B__lr5e5_seed102_ao` | `chat_answer_only` | 60.32 | 91.27 | 60.32 | — | 2.41 | 1610 |
| `Qwen3.5-2B__S0_seed102` | `two_part` | 14.29 | 28.57 | 19.05 | 55.56 (+329 ms) | 1.86 | 2925 |
| `Qwen3.5-2B__S1_seed102` | `two_part` | 7.14 | 15.08 | 7.14 | 53.17 (+327 ms) | 1.80 | 3317 |
| `Qwen3.5-2B__base` | `two_part` | 80.95 | 97.62 | 80.95 | 83.33 (+385 ms) | 1.85 | 6746 |
| `Qwen3.5-2B__base_ao` | `chat_answer_only` | 61.11 | 94.44 | 61.11 | — | 1.68 | 602 |
| `Qwen3.5-2B__chat_tmpl_lr2e4_seed102` | `two_part` | 17.46 | 20.63 | 51.59 | 80.16 (+311 ms) | 1.85 | 6114 |
| `Qwen3.5-2B__chat_tmpl_lr2e4_seed102_ao` | `chat_answer_only` | 43.65 | 60.32 | 50.79 | — | 1.70 | 762 |
| `Qwen3.5-4B__S0_seed102` | `two_part` | 10.32 | 11.90 | 11.11 | 90.48 (+734 ms) | 3.16 | 7016 |
| `Qwen3.5-4B__S1_seed102` | `two_part` | 7.94 | 7.94 | 65.87 | 89.68 (+732 ms) | 3.16 | 7545 |
| `Qwen3.5-4B__base` | `two_part` | 95.24 | 98.41 | 95.24 | 96.83 (+801 ms) | 3.15 | 9616 |
| `Qwen3.5-4B__chat_tmpl_lr1e5_seed42` | `two_part` | 93.65 | 98.41 | 93.65 | — | 3.11 | 10341 |
| `Qwen3.5-4B__lr1e5_seed102` | `two_part` | 92.06 | 98.41 | 92.06 | — | 3.11 | 12030 |
| `Qwen3.5-4B__lr2e4_seed102` | `two_part` | 15.08 | 16.67 | 15.87 | 88.10 (+763 ms) | 3.16 | 7897 |
| `Qwen3.5-4B__lr5e5_seed102` | `two_part` | 90.48 | 96.03 | 90.48 | 93.65 (+783 ms) | 3.17 | 10711 |

## Native Chat-Template High-LR (`2e-4`) QLoRA Control (`Qwen3.5-2B`, `seed=102`)

- **Recipe**: Identical 4-bit NF4 QLoRA (`r=8, alpha=16, dropout=0.05`, all 7 linear projections, `paged_adamw_8bit`, cosine, warmup 13, 3 epochs = `264` steps, native `bf16`), replacing ONLY the raw `'问题：{q}\n答案：'` wrapper with Qwen3.5's native `apply_chat_template(..., enable_thinking=False)` while asserting token-for-token identical supervised `answer + EOS` labels across all 700 pairs (`0` truncations).
- **Training loss & VRAM**: mean loss `1.6830` (step 20: `2.4225` → final: `1.2742`), peak VRAM `4.14 GiB`, elapsed `18.0 min`.
