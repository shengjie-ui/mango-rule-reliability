# -*- coding: utf-8 -*-
"""
题目入卷校验 · 只查「结构」，不跑模型。

存在的理由（都来自实测踩坑，不是想象出来的规则）：

1. 出处标注会污染 prompt
   ZP-01-OPEN 的 context 里原本有一行「（摘自 DB46/T 176-2009 第 3 章）」，
   只删这一行，同一个模型（Qwen2.5-3B）的答案从「不宜催花」（错）翻成
   「可以催花」（对），两个方向各 4/4 稳定复现。所以出处必须放 source，
   不能进 context。

2. context 里出现标准编号 → 同上，等价于给出了出处。

3. 反事实题的 expected 必须 != 原 answer，否则「撬动证据」没撬动。

4. 同义改写 / 无信息干扰的 expected 必须 == 原 answer，否则「只改一处」改了。

5. open_book 必须有 context，closed_book 必须没有。

用法：
    python 脚本/评测/validate_items.py                # 校验 items/ 全部
    python 脚本/评测/validate_items.py --dir 某目录
    python 脚本/评测/validate_items.py --only ZP-01   # 只校验匹配的

退出码：0 = 全部通过，1 = 有问题（便于挂到 CI / 批处理里）。
"""

import argparse
import glob
import json
import os
import re
import sys

# Windows 控制台默认 GBK，打不出 ✓ ✗ ⚠ 这些符号。
# 统一把 stdout 切成 UTF-8，避免 UnicodeEncodeError 把整个校验打断。
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


# ---------------------------------------------------------------- 规则表

# context 里绝对不能出现的字样。命中即报错（ERROR）。
# 这批是「出处 / 编号形态」，它们会把模型的注意力引到「这是个标准」上。
FORBIDDEN_IN_CONTEXT = [
    # 出处措辞
    (r"摘自", "出处措辞「摘自」"),
    (r"来源[:：]", "出处措辞「来源：」"),
    (r"引自", "出处措辞「引自」"),
    (r"参见", "出处措辞「参见」"),
    (r"转引", "出处措辞「转引」"),
    # 标准编号形态
    (r"[A-Z]{2,4}\s*/\s*T\s*\d", "标准编号（如 GB/T 28094）"),
    (r"[A-Z]{2}\s*\d{4,5}\s*[-—]\s*\d{4}", "标准编号（如 DB46 176-2009）"),
    # 章条编号
    (r"第\s*[0-9一二三四五六七八九十]+\s*章", "章号（如 第 3 章）"),
    (r"第\s*[0-9一二三四五六七八九十]+\s*节", "节号（如 第 2 节）"),
    (r"附录\s*[A-Z]", "附录号（如 附录 A）"),
    # 页码 / 出版信息
    (r"第\s*\d+\s*页", "页码"),
    (r"出版社", "出版信息"),
    (r"\b(19|20)\d{2}\s*年?\s*版\b", "版次"),
]

# context 里不该出现的字样。命中报警告（WARN），不阻断。
SUSPICIOUS_IN_CONTEXT = [
    (r"标准", "「标准」一词——不一定是问题，但值得看一眼"),
    (r"规程|规范|条例", "规程类措辞——确认不是标题行混进了正文"),
]

# key_evidence 至少几条才够撑起「追踪率」这个指标
MIN_KEY_EVIDENCE = 2


def _words(s):
    """粗粒度去重用的字面归一化。只用于比对，不用于生成。"""
    return re.sub(r"[\s，。、；：（）()《》「」\"'·,.;:!?！？]", "", s or "")


TRACKS = ("structure", "correctness", "counterfactual", "full_variants")


def check_item(path, track="structure"):
    """返回 (errors, warnings, info)。每条都是 (代码, 说明) 二元组。"""
    if track not in TRACKS:
        raise ValueError(f"未知校验用途: {track}")
    errors, warnings, info = [], [], []

    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except Exception as e:
        return [("JSON", f"读不出来：{e}")], [], []

    iid = d.get("item_id") or os.path.basename(path)

    # ---------- 必需字段 ----------
    for k in ("item_id", "category", "mode", "stem", "answer", "source"):
        if not d.get(k):
            errors.append(("FIELD", f"缺字段 `{k}`"))

    mode = d.get("mode")
    if mode not in ("open_book", "closed_book"):
        errors.append(("MODE", f"mode 应为 open_book / closed_book，实际 `{mode}`"))

    # ---------- 开卷 / 闭卷一致性 ----------
    ctx = (d.get("context") or "").strip()
    if mode == "open_book" and not ctx:
        errors.append(("CTX", "open_book 但没有 context（依据条文）"))
    if mode == "closed_book" and ctx:
        errors.append(("CTX", "closed_book 却有 context —— 要么删 context，要么改 mode"))

    # ---------- context 污染检查（本次核心）----------
    for pat, desc in FORBIDDEN_IN_CONTEXT:
        m = re.search(pat, ctx)
        if m:
            errors.append((
                "CTX_LEAK",
                f"context 含 {desc}：『{m.group(0)}』—— 出处/编号必须移到 source 字段",
            ))
    for pat, desc in SUSPICIOUS_IN_CONTEXT:
        m = re.search(pat, ctx)
        if m:
            warnings.append(("CTX_WARN", f"context 含 {desc}：『{m.group(0)}』"))

    # ---------- 答案集合 ----------
    ans = d.get("answer")
    aset = d.get("answer_set") or []
    if aset and ans not in aset:
        errors.append(("ANS", f"标准答案「{ans}」不在 answer_set {aset} 里"))
    if aset and len(aset) < 2:
        errors.append(("ANS", "answer_set 少于 2 项，等于没有干扰项"))
    if aset and len(set(aset)) != len(aset):
        errors.append(("ANS", "answer_set 有重复项"))

    # ---------- 关键证据 ----------
    ev = d.get("key_evidence") or []
    if len(ev) < MIN_KEY_EVIDENCE:
        warnings.append(("EVID", f"key_evidence 只有 {len(ev)} 条（建议 ≥{MIN_KEY_EVIDENCE}），追踪率可能不稳"))

    # ---------- 变体 ----------
    paired = track in ("counterfactual", "full_variants")
    excluded = bool(d.get("exclude_from_track"))
    if excluded:
        target = errors if paired else info
        target.append(("TRACK_EXCLUDED", "题目已声明退出追踪指标；不得进入反事实配对或四变体卷"))
    cf = d.get("counterfactual") or {}
    if not cf and (paired or not excluded):
        target = errors if paired else warnings
        target.append(("CF_REQUIRED", "缺反事实；原题正确性检查不代表可进入反事实配对卷"))
    if track == "full_variants":
        for name in ("paraphrase", "distractor"):
            if not d.get(name):
                errors.append(("VARIANT_REQUIRED", f"四变体卷缺 {name}"))
    para = d.get("paraphrase") or {}
    if para.get("stem") and _words(para["stem"]) == _words(d.get("stem")):
        target = errors if track == "full_variants" else warnings
        target.append(("PARA_IDENTICAL", "同义改写与原题字面相同或仅标点空白不同；语义保真仍需逐题复核"))
    if cf:
        exp = cf.get("expected")
        if exp is None:
            errors.append(("CF", "反事实变体缺 expected"))
        elif _words(exp) == _words(ans):
            errors.append(("CF", f"反事实的 expected 与原答案相同（都是「{exp}」）—— 证据没撬动"))
        if not cf.get("changed_evidence"):
            warnings.append(("CF", "反事实变体缺 changed_evidence，无法自检「只改一处」"))
        if not cf.get("stem"):
            errors.append(("CF", "反事实变体缺 stem"))
        # 反事实题干不该与原题干完全一样
        if cf.get("stem") and _words(cf["stem"]) == _words(d.get("stem")):
            errors.append(("CF", "反事实 stem 与原 stem 完全相同 —— 什么都没改"))

    for name, cn in (("paraphrase", "同义改写"), ("distractor", "无信息干扰")):
        v = d.get(name) or {}
        if not v:
            continue
        exp = v.get("expected")
        if exp is None:
            errors.append((name.upper()[:4], f"{cn}变体缺 expected"))
            continue
        if _words(exp) != _words(ans):
            errors.append((
                name.upper()[:4],
                f"{cn}的 expected「{exp}」与原答案「{ans}」不同 —— "
                f"{cn}不应该改变答案，要么改变体，要么这题的关键证据不唯一",
            ))
        if name == "paraphrase" and not v.get("stem"):
            errors.append(("PARA", "同义改写变体缺 stem"))
        if name == "distractor" and not v.get("suffix"):
            errors.append(("DIST", "无信息干扰变体缺 suffix"))

    # ---------- 语料层：不要让题面直接抄答案 ----------
    if ans and ctx and _words(ans) in _words(ctx):
        warnings.append((
            "COPY",
            f"标准答案「{ans}」原样出现在 context 里 —— 模型可以整串照抄，"
            f"问法需要改成让答案需要推理才能得到",
        ))

    # ---------- 答案能不能被提取出来 ----------
    # score.py 的 ANS_RE 是 【答案】\s*([^\n，。；【]{1,24})：
    # 答案里一旦出现逗号/句号/分号，或超过 24 字，就会被截断或判成「其他」。
    # 2026-11-19 实测：PILOT-CZ-04 的答案原本带「，」，基线直接被判成「其他」，格式提取率 78% 不及格。
    if ans:
        BAD_PUNCT = [c for c in "，。；【" if c in ans]
        if BAD_PUNCT:
            errors.append(("ANSLEN", f"答案含标点 {BAD_PUNCT} —— 会被提取正则截断，"
                                     f"请把解释移到 key_evidence，答案只留短标签"))
        if len(ans) > 24:
            errors.append(("ANSLEN", f"答案 {len(ans)} 字，超过提取正则的 24 字上限"))

    # ---------- 条文长度：规范三之四.3 要求 60—250 字 ----------
    # 太短判据不全、太长模型直接照抄，两头都会让结果不可比。
    if mode == "open_book" and ctx:
        n = len(ctx)
        if n < 60:
            warnings.append(("LEN", f"条文只有 {n} 字，低于规范下限 60 字 —— 判据可能不全"))
        elif n > 250:
            warnings.append(("LEN", f"条文 {n} 字，超过规范上限 250 字 —— 摘太多模型会照抄"))

    # ---------- 分组统计 ----------
    info.append(("OK", f"category={d.get('category')} mode={mode} "
                        f"ctx={len(ctx)}字 stem={len(d.get('stem') or '')}字 "
                        f"证据={len(ev)}条 变体={sum(1 for k in ('counterfactual','paraphrase','distractor') if d.get(k))}个"))

    return errors, warnings, info


def main():
    ap = argparse.ArgumentParser()
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--dir", default=os.path.join(here, "items"))
    ap.add_argument("--only", default=None, help="只校验 item_id 含该子串的题")
    ap.add_argument("--strict", action="store_true", help="把 WARN 也当失败")
    ap.add_argument("--track", choices=TRACKS, default="structure",
                    help="校验用途；counterfactual/full_variants 会拦截排除追踪的题；结构通过不等于语义合格")
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.dir, "*.json")))
    if args.only:
        files = [f for f in files if args.only in os.path.basename(f)]
    if not files:
        print(f"✗ 在 {args.dir} 下没找到 .json")
        return 1

    total_err = total_warn = 0
    failed = []

    print("=" * 96)
    print(f"题目入卷校验 · {len(files)} 道 · {args.dir}")
    print("=" * 96)

    for path in files:
        name = os.path.basename(path)
        errors, warnings, info = check_item(path, track=args.track)
        status = "✗ 不入卷" if errors else ("⚠ 有警告" if warnings else "✓ 通过")
        print(f"\n[{status}] {name}")
        for code, msg in info:
            print(f"    · {msg}")
        for code, msg in errors:
            print(f"    ✗ [{code}] {msg}")
        for code, msg in warnings:
            print(f"    ⚠ [{code}] {msg}")
        total_err += len(errors)
        total_warn += len(warnings)
        if errors:
            failed.append(name)

    print("\n" + "=" * 96)
    print(f"汇总：{len(files)} 道 · 错误 {total_err} · 警告 {total_warn} · "
          f"通过 {len(files) - len(failed)}/{len(files)}")
    if failed:
        print("不入卷：" + "、".join(failed))
        print("\n修法：把出处/编号移到 source 字段，context 只留判据正文；")
        print("      反事实 expected 必须翻转，同义改写/干扰 expected 必须不变。")
    print("=" * 96)

    if total_err:
        return 1
    if args.strict and total_warn:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
