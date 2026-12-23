# Task #11: 模型权重指纹、Tokenizer、硬件与 AI 辅助工具完整披露台账（SI Table S2 + Back Matter）

## 一、四款基座模型精确标识与硬件环境

| 模型 | HuggingFace 仓库 ID | 许可证 | 架构类 | `config.json` SHA-256 (前12位) | `tokenizer.json` SHA-256 (前12位) | 训练硬件与峰值显存 |
|---|---|---|---|---|---|---|
| Qwen3.5-4B | `Qwen/Qwen3.5-4B` | Apache-2.0 | `Qwen3_5ForConditionalGeneration` | `ddc63e1c717a` | `5f9e4d4901a9` | NVIDIA GeForce RTX 4060 Laptop GPU (8 GB VRAM, local)（5.96 GiB） |
| Qwen3.5-2B | `Qwen/Qwen3.5-2B` | Apache-2.0 | `Qwen3_5ForConditionalGeneration` | `ed1c1723241f` | `5f9e4d4901a9` | Kaggle Cloud NVIDIA Tesla T4 ×2 (16 GB VRAM/GPU)（4.12 GiB） |
| MiniCPM3-4B | `openbmb/MiniCPM3-4B` | Apache-2.0 (OpenBMB) | `MiniCPM3ForCausalLM` | `cf1d08cb7c18` | `b00802b71a61` | NVIDIA GeForce RTX 4060 Laptop GPU (8 GB VRAM, local)（3.45 GiB） |
| Phi-3.5-mini-instruct | `microsoft/Phi-3.5-mini-instruct` | MIT | `Phi3ForCausalLM` | `224de4f6a15b` | `9e2ae3d66819` | Kaggle Cloud NVIDIA Tesla T4 ×2 (16 GB VRAM/GPU)（3.06 GiB） |

## 二、软件依赖与 Qwen3.5 `enable_thinking=False` 公平性说明
- **统一软件栈**：`torch 2.14.1+cu126`、`transformers 5.22.2`、`peft 0.21.3`、`datasets 5.2.0`、`accelerate 1.15.0`、`bitsandbytes 0.50.2`、`safetensors 0.8.0`。
- **思考开关公平性**：Qwen3.5 系列原生对话模板默认开启长思维链思考块（`<think>...</think>`），而 MiniCPM3-4B 与 Phi-3.5-mini-instruct 不具备原生思考开关。若不关闭 Qwen3.5 思考模式，长思考链一方面会在 512 词元上限下触发不公平截断，另一方面会造成推理预算不对等；因此全实验显式设置 `enable_thinking=False`（渲染空思考块 `<think>\n\n</think>\n\n`），确保四款模型在同一 512 词元预算与两段式输出协议下公平对比。

## 三、生成式 AI 使用透明披露（符合 MDPI Generative AI Policy）
- **阶段一失效初筛标注（240 条分层样本）**：在作者制定的 L0–L6 互斥分类手册（v1.1）与模型身份完全遮蔽条件下，由大语言模型助手（Google Gemini 系列，隐去模型名称/学习率/种子/自动判分）逐条产出初筛标签、3 项辅助标记与原文引文；该初筛**不替代且不修改**任何主评分，且随后由 4 名人类独立评审者在无 AI 标签预填的离线界面中完成 600 人次盲评复核（R1 全量复核 240/240 = 100%，R2–R4 共评 120/240 = 50%；核心不可解析域 AI 估计 L1 = 78.04% vs R1 人工估计 78.20%，人机 Cohen's κ = 0.728–0.858）。
- **题库页码核对与脚本辅助**：AI 辅助核查了 126 题标准条文页码与编程/图表脚本及文字润色；所有实验设计、数据统计、最终 126 题双人农学全量复核及科学结论均由人类作者独立审核并承担全部责任。