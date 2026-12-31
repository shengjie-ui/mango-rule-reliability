<div align="center">

# 🥭 芒果规则可靠性（`mango-rule-reliability`）

**领域 QLoRA 微调下「格式合规」与「规则判断可靠性」的解耦诊断评测**  
*基于中国芒果农艺标准的配对诊断评测基准*

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](requirements-replay.txt)
[![Formal Runs](https://img.shields.io/badge/Formal%20Runs-193%2C734-orange.svg)](#关键发现)
[![Human Blind Review](https://img.shields.io/badge/Human%20Review-600%20Annotations%20(%CE%BA%3D0.84)-purple.svg)](#人工盲审信度)
[![Replay](https://img.shields.io/badge/CPU%20Replay-Zero%20GPU%20Required-brightgreen.svg)](#快速开始零-gpu-复算)

[English](README.md) | [简体中文](README_zh.md) | [发布范围与隐私边界](RELEASE_SCOPE.md)

</div>

---

<p align="center">
  <img src="assets/fig0_graphical_abstract.png" width="92%" alt="Graphical Abstract：4 个边缘模型、172,440 次正式运行的五阶段诊断评测"/>
</p>

## 概述

在部署于 **8 GB 消费级 GPU** 的结构化农业问答系统中，下游软件从模型回复最后一行的闭合标签读取答案。在单段农艺问答数据上进行激进 4-bit QLoRA 微调后，模型常常在正文里已经给出正确的规则判断，却仅仅因为缺失末尾 `Answer:` 行而在严格评分下判错。

本仓库公开支撑以下评测的**文本脱敏计分派生数据、匿名多人盲审标签、抽样权重与确定性纯 CPU 复算套件**：覆盖 **19 份公开中国芒果农艺标准**、**126 道锁定的互不重叠确认题（15 份来源文档）**、**4 个轻量级开源权重 LLM（172,440 次正式运行、35 个模型检查点）**。

> **不需要 GPU，也不需要任何 LLM API。** 所有表格计数、配对准确率/可解析率轨迹、整群自助法对比、61 域加权失败估计与 4 人 Fleiss' κ，都可通过 `python -B run_all.py` 在本机数秒内确定性复算。

<p align="center">
  <img src="assets/fig1_architecture.png" width="92%" alt="评测架构与诊断流程"/>
</p>

---

## 关键发现

### 1. 跨模型、跨规模的学习率剂量响应（126 道锁定原题）

| 边缘模型（8 GB 显存） | 训练峰值显存 | `Base` 严格/可解析 (%) | `1e-5` 严格/可解析 (%) | `5e-5` 严格/可解析 (%) | `2e-4` 严格/可解析 (%) | 同 12 题干净前缀可解析率恢复 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Qwen3.5-4B`**（主模型，54,000 次） | 6,106 MB | 93.33 / 98.17 | 92.94 / 98.06 | 83.89 / 89.72 | **22.58 / 24.56** | `2e-4`：**+49.17 pp** |
| **`Qwen3.5-2B`**（降规模，37,800 次） | 4,217 MB | 77.54 / 94.52 | 75.67 / 91.51 | **30.20 / 37.50** | **14.01 / 23.73** | `5e-5`：**+47.50 pp** |
| **`MiniCPM3-4B`**（跨家族，37,800 次） | 3,537 MB | 66.43 / 95.56 | 65.87 / 95.24 | 66.31 / 93.97 | 56.59 / 87.46 | `2e-4`：+7.50 pp |
| **`Phi-3.5-mini`**（低基线端点，37,800 次） | 3,132 MB | 22.70 / 34.92 | 22.10 / 31.03 | 5.04 / 6.43 | 2.98 / 3.97 | `5e-5`：**+45.42 pp** |

- **保守的学习率也没有收益（天花板效应之外同样如此）**：`1e-5` 相对 `Base` 在 `Qwen3.5-4B`（`-0.40 pp`）、`Qwen3.5-2B`（`-1.87 pp`）与 `MiniCPM3-4B`（`-0.56 pp`）上均无可靠准确率提升。
- **随容量前移的格式悬崖**：`Qwen3.5-2B` 把纯格式缺失悬崖从 `2e-4` 左移到 `5e-5`（1,575 条不可解析中 1,031 条为 `U1`，即正常 `<eos>` 但缺少答案行），到 `2e-4` 才进入格式+内容双重退化。
- **架构边界**：`MiniCPM3-4B` 默认输出 9.5 token 的单行裸标签（两部分结构仅 `1.3%`），因此不存在 `<eos>` 缺失悬崖（`2e-4` 时 `U1` 只有 `20/2,520`）。
- **选择性分类陷阱**：只在可解析输出上报告条件准确率会引入正向易题选择偏差（`Qwen3.5-4B` 在 `2e-4` 为 `+2.35 pp`；`Phi-3.5-mini` 在 `5e-5` 高达 `+54.34 pp`）。

<p align="center">
  <img src="assets/fig8_multifamily_generalization.png" width="92%" alt="跨家族与跨规模的学习率剂量响应"/>
</p>

### 2. 受控监督边界消融（`S0` vs `S1`，`Qwen3.5-4B`，`lr=2e-4`，5,040 次运行）

保持 `700/700` 条 token 化输入序列完全不变，仅把两个 `答案：` token 移入 loss 监督（`34,805 → 36,205` 监督 token/epoch），会改变输出呈现方式，并在**严格评分与事后诊断评分下产生方向相反的变化**：

| 评分口径（每臂 `N = 2,520`） | `S0`（`答案：` 被 mask） | `S1`（`答案：` 纳入监督） | `S1 − S0` |
| :--- | :---: | :---: | :---: |
| **主终点：冻结严格解析器（可解析率 / 严格正确率）** | 28.02% / **25.91%** | 12.22% / **11.27%** | **−15.79 pp** / **−14.64 pp**（`[-17.03, -12.39]`） |
| *事后诊断 1*：在最后一个行内 `答案：` 前插入单个 `\n`，其余冻结解析器规则不变 | 31.94% / 29.25% | 71.55% / **65.12%** | +39.60 pp / **+35.87 pp**（+1,357 条恢复） |
| *事后诊断 2*：宽松的末标签归一化唯一匹配（含 72 条重复标签行） | 31.94% / 29.25% | 74.40% / **67.98%** | +42.46 pp / **+38.73 pp** |

> `U1` 缺标签从 `1,536 → 459` 下降，而 `U2` 行内标签从 `213 → 1,706` 上升（`1,624` 单标签 + `82` 多标签）。由于两臂都没有监督前置换行，这项受控消融只说明输出格式与严格下游评分对监督边界的敏感性，不主张「换行监督」是被独立检验的唯一原因，也不主张平移后可解析子集上的推理保持不变。

### 3. 人工盲审信度（600 人次独立标注）

四位独立人工复核人（`R1–R4`）通过**零预填**网页界面审计了身份盲化的 240 题分层样本池（`R1`：全部 240 题；`R2–R4`：共享的 120 题分层子集；与主 AI 审计的原文引用重叠为 0%）：

- **4 人评分者间信度（`n = 120 × 4`）**：Fleiss' **κ = 0.8385**（细标签 `L0–L6`）与 **κ = 0.8859**（合并 `L2/L3` 内容错误的功能分组；85.83% 完全一致）。
- **人工与主审计一致率**：`R1`（`n = 240`）为 **92.08%（κ = 0.8786）**；`R2–R4`（各 `n = 120`）为 **87.50%–93.33%（κ = 0.8132–0.8993）**。
- **加权核心域稳定性（`Qwen3.5-4B lr2e4` 不可解析域，`N = 7,731`，`n = 32`）**：主审计估计 **78.04%** 纯格式失败（`L1`）与 **15.65%** 内容错误（`L2/L3`）；完整独立人工审计（`R1`）给出 **78.20%** `L1`（另 + 3.07% 同义 `L0`）与 **12.42%** `L2/L3`（`L4` 两者均为 6.31%；`L5` 明确反驳前提在所有人工标注中为 **0 / 600**）。

---

## 快速开始（零 GPU 复算）

```bash
git clone https://github.com/shengjie-ui/mango-rule-reliability.git
cd mango-rule-reliability
pip install -r requirements-replay.txt
python -B run_all.py
```

### 校验覆盖（`run_all.py`）
1. `verify_archive.py` —— 校验 `MANIFEST.json` 中的 SHA-256、所有 JSONL 派生文件的行数，并复算全部 **61 个加权 Stage-1 域**（`weighted_audit/replay_weights.py`）。
2. `minimal_cpu_v0_2/replay.py` —— 运行 11 项解析器单元自检与合成整群自助法健全性检查。
3. `numeric_replay.py` —— 复算全部 50 个 `Qwen3.5-4B` 正式分组（54,000 行）、受控种子配对对比与 Stage-2 LOSO 诊断范围（184 行）。
4. `multifamily_replay.py` —— 复算全部 113,400 条跨家族/跨规模记录（`Qwen3.5-2B`、`MiniCPM3-4B`、`Phi-3.5-mini`），核验精确配对点估计与选择偏差。
5. `human_review_replay.py` —— 复算 4 人 Fleiss' κ（0.8385 / 0.8859）、两两 Cohen's κ，以及 `R1` 在 `N = 7,731` 核心不可解析域上的加权敏感性（600 条标注）。
6. `format_ablation_replay.py` —— 校验全部 5,040 条监督边界消融记录（`S0` vs `S1`，`Qwen3.5-4B`，`lr=2e-4`）：主终点严格可解析率/准确率、两种事后诊断、`U1`/`U2` 计数，以及精确配对 `S1 − S0` 两训练种子题目均值差。

---

## 仓库结构

```text
mango-rule-reliability/
├── README.md                                  # 英文主页（本页的中文对应）
├── README_zh.md                               # 简体中文说明（本页）
├── RELEASE_SCOPE.md                           # 数据范围、脱敏与版权边界
├── LICENSE                                    # MIT 许可证
├── CITATION.cff                               # GitHub 引文元数据
├── MANIFEST.json                              # 全文件可移植 SHA-256 清单
├── REPRODUCIBILITY.md                         # 复算命令与环境说明
├── DATA_RELEASE.md                            # 公开字段与排除项
├── requirements-replay.txt                    # 纯 CPU 最小依赖（NumPy）
├── run_all.py                                 # 单命令 CPU 校验入口
├── verify_archive.py                          # 哈希、行数与加权域校验
├── numeric_replay.py                          # Qwen3.5-4B（54,000）+ Stage-2（184）数值校验
├── multifamily_replay.py                      # 3 个新家族（113,400）数值校验
├── human_review_replay.py                     # 4 人盲审（600）κ 与权重校验
├── format_ablation_replay.py                  # S0/S1 监督边界消融（5,040）校验
├── assets/                                    # README 展示用出版级配图
├── data/
│   ├── formal_scored_records.jsonl            # 54,000 条匿名 Qwen3.5-4B 正式记录
│   ├── multifamily_formal_scored_records.jsonl.gz  # 113,400 条匿名 3 家族正式记录
│   ├── format_ablation_scored_records.jsonl   # 5,040 条匿名 S0/S1 消融记录
│   ├── stage1_AI_annotation_labels.jsonl      # 240 条主盲审标签（文本脱敏）
│   ├── stage1_human_review_4raters_labels.jsonl    # 600 条匿名 4 人标签（R1–R4）
│   ├── stage2_development_scored_records.jsonl     # 184 条 Stage-2 开发诊断记录
│   └── training_supervision_audit.json        # 无内容的 A700 token 监督汇总
├── weighted_audit/                            # 抽样设计、权重与 61 域估计器
├── minimal_cpu_v0_2/                          # 冻结严格解析器与合成示例套件
└── schema_tools/                              # 四轨结构题目校验器
```

---

## 范围、隐私与数据可用性

- **已包含**：带稳定匿名 ID（`I0001–I0126`、`S001–S015`、`R1–R4`）的文本脱敏计分派生数据、SHA-256 溯源哈希、抽样权重，以及 MIT 许可证下的确定性纯 CPU 验证脚本。
- **按设计排除**：受版权保护的第三方中国农业标准 PDF、标准原文条款、原始提示词、自由生成长文本、LoRA 适配器权重与私有 ID 映射。公开的国家/地方标准可通过 `openstd.samr.gov.cn` 与 `dbba.sacinfo.org.cn` 合法获取。

---

## 引用

若使用本诊断框架、解析器或计分基准派生数据，请引用：

```bibtex
@misc{mango_rule_reliability_2026,
  title  = {Decoupling Format Compliance from Rule-Judgment Reliability under Domain QLoRA Fine-Tuning: A Paired Diagnostic Evaluation on Chinese Mango Agronomy Standards},
  author = {shengjie-ui and contributors},
  year   = {2026},
  url    = {https://github.com/shengjie-ui/mango-rule-reliability},
  note   = {MIT License reproducibility archive (v4.2.0); author metadata to be updated upon journal publication}
}
```

机器可读的引文记录见 [`CITATION.cff`](CITATION.cff)。

---

## `v4.2.0` 审稿透明化升级清单（守住版权红线）

- **完整提示词模板与 S0/S1 损失掩码规范**：[`prompts/prompt_templates.md`](prompts/prompt_templates.md)
- **126 题脱敏标准/条款/页码元数据索引**：[`metadata/benchmark_126_redacted_index.csv`](metadata/benchmark_126_redacted_index.csv)（零版权标准全文、零本地路径）
- **5 道正文代表性样例题**：[`examples/sample_items_5.json`](examples/sample_items_5.json)
- **`A_700` 27 份训练来源清单与质控协议**：[`metadata/A700_27_sources_and_protocol.csv`](metadata/A700_27_sources_and_protocol.csv)
- **`49:7 → 30:26` 极性均衡规则与零近似敏感性复算**：[`metadata/polarity_49_7_sensitivity.md`](metadata/polarity_49_7_sensitivity.md)
- **四款模型 HuggingFace 指纹/硬件/软件栈与 MDPI AI 披露台账**：[`metadata/models_hardware_ai_disclosure.md`](metadata/models_hardware_ai_disclosure.md)
- **受版权保护标准合理学术核验协议（DUA）与 Zenodo DOI 发布指引**：[`DUA_COPYRIGHT_ACCESS.md`](DUA_COPYRIGHT_ACCESS.md)、[`ZENODO_RELEASE_GUIDE.md`](ZENODO_RELEASE_GUIDE.md)

---

## `v4.4.0` 更新说明

- 新增 **`extended_results/task03_v30_greedy_decoupling_chat_*`**（2,520 条单卡 8 GB RTX 4060 `T = 0` 贪心验证记录；全归档合计 **188,064** 条）：包含显存/延迟实测、零重训两步格式解耦闭集选择（100% 可解析；Qwen3.5-4B 基座 **96.83%**）、跨家族 `MiniCPM3-4B` 仅答对照及原生对话模板微调对照（`Qwen3.5-4B 1e-5` 与 `Qwen3.5-2B 2e-4`）。
- 纯 CPU 离线复核：`python -B extended_results/replay_task03_v30.py`。

---

## `v4.5.0` 更新说明

- 新增 **`extended_results/task04_v31_*`**（1,890 条 126 题正式集 + 432 条独立开发集早停 `T = 0` 记录；全归档累计 **189,954** 条受控运行）：含闭卷隐藏条文对照、三模型任务与格式对齐正向对照（`TA-184`，9 份零重叠外部标准 + Epoch 1–3 早停）、`4B/2B` 原生对话模板 `A_700 2e-4` 对照、126 题正式集农艺错判普查及 `G = 15` BCa/Cluster-*t*/Wilcoxon 稳健性表。
- 纯 CPU 离线复核：`python -B extended_results/replay_task04_v31.py`。

---

## `v4.6.0` 更新说明

- 新增 **`extended_results/task05_v32_*`**（1,134 条 126 题正式集 + 72 条独立开发集早停 `T = 0` 记录；全归档累计 **191,088** 条正式/对照运行 + **504** 条开发早停运行）：含三模型零训练 `2-shot` 正反事实示例基线、`Qwen3.5-2B` 原生对话模板双种子 `{102, 2026}` Epoch 1–3 完整早停对称数据、独立子进程显存峰值重测、126 题按 7 类实际农事操作逐题重归类（`metadata/benchmark_126_agronomic_operations.csv`）、Table 7 `G = 15` 簇置信区间与高基线饱和等效检验，以及 `A_700` 跨语料 4-gram Jaccard 相似度上限。
- 纯 CPU 离线复核：`python -B extended_results/replay_task05_v32.py`。

---

## `v4.7.0` 更新说明

- 新增 **`extended_results/task06_v33_*`**（630 条 126 题正式集 + 216 条独立开发集早停 `T = 0` 记录；全归档累计 **191,718** 条正式/对照运行 + **720** 条开发早停运行）：补齐三模型 `TA-184` 正向对照第二随机种子（`seed2026`）完整双种子 `{102, 2026}` 对称评估及 `TA-184 vs. 2-shot` 15 簇配对显著性检验、新增输入完全一致的 `S2`（完整解掩 `\n答案：` 全部 3 个词元）跨规模消融对照、两步解耦阶段 1–2 判定一致性（`L3`）核查及全部标准现行有效性标注。
- 纯 CPU 离线复核：`python -B extended_results/replay_task06_v33.py`。

---

## `v4.8.0` 更新说明

- 新增 **`extended_results/task07_v34_*`**（2,016 条 126 题正式集 + 216 条独立开发集早停 `T = 0` 记录；全归档累计 **193,734** 条正式/对照运行 + **936** 条开发早停运行［覆盖全部 12 条微调轨迹 + 3 基座］）：补齐 `MiniCPM3-4B`（`s102`、`s2026`）与 `Qwen3.5-4B`（`s2026`）的第 2 步原生 `chat_template` `A_700` + `dev-24` 早停轨迹，实现第 2 步与第 3 步完全对称的 **3 模型 × 2 随机种子 `{102, 2026}`** 矩阵。
- 纯 CPU 离线复核：`python -B extended_results/replay_task07_v34.py`。
