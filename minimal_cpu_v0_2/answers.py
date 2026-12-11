# -*- coding: utf-8 -*-
"""answers.py —— 答案判分（闭卷探针与复盘共用）

为什么单独写（2026-11-21 验收发现）：
    旧判分是 `标准答案 in 模型输出` 的子串匹配，两个方向都会错：
      · 漏判：标准「暂不套袋」，模型答「不可以」→ 判错
      · 误判：标准「达标」，模型答「不达标」→ 「达标」是「不达标」的子串，判对

本模块的判法：
    1. 归一化：全角/半角、空格、标点、`~`→`至`、`d`→`天`、中文数字等级→阿拉伯数字
    2. 判极性：否定前缀（不/未/暂不/不能/不可/不宜/否/没）为负，肯定词（是/可以/能/达标）为正
    3. 先看「是/否/可以/不可以」这类确认词：只在题目本身是是非型时，按极性判
    4. 再看核心片段：标准与输出都要出现同一核心词，且**极性一致**，才算对
    5. 长短语（≥8 字）按覆盖率判：核心片段覆盖率 ≥0.6 且极性一致

判不了的（需要人工）：
    · 等级类「轻度/中度」与「1级/2级」的对应关系（依赖具体标准的分级表）
    · 同义但完全不同的说法（如「换接穗」与「剪除枯死部分重接」）
这些会返回 False，并在 reason 里标 `待人工`，不静默算对。
"""

import re
import unicodedata

NEG = ("不计入", "不达标", "不符合", "不可以", "不能", "不可", "不宜",
       "不应", "不得", "暂不", "无需", "不需要", "否", "不是", "没有")
POS_CONFIRM = ("是", "对", "可以", "能", "行", "应当", "应该", "需", "要", "符合",
               "达到", "达标", "计入", "通过", "允许")


def norm(s):
    s = unicodedata.normalize("NFKC", str(s or ""))
    s = s.replace("～", "至").replace("~", "至").replace("—", "至")
    s = re.sub(r"(\d)\s*d\b", r"\1天", s, flags=re.I)
    s = re.sub(r"[\s，。；：、（）()【】「」\"'`,.!?%]", "", s)
    s = s.replace("壹", "1").replace("贰", "2").replace("叁", "3").replace("肆", "4")
    cn = {"一": "1", "二": "2", "三": "3", "四": "4", "五": "5",
          "六": "6", "七": "7", "八": "8", "九": "9", "十": "10"}
    # 只把「一级」「二级」这类等级写法换掉，避免把「一次」也换掉
    s = re.sub(r"([一二三四五六七八九十])\s*级", lambda m: cn[m.group(1)] + "级", s)
    return s


def polarity(s):
    """-1 否定 / +1 肯定 / 0 中性。只看开头，避免「不达标」里的「达标」干扰。"""
    t = norm(s)
    if not t:
        return 0
    if any(t.startswith(k) for k in NEG):
        return -1
    if any(t.startswith(k) for k in POS_CONFIRM):
        return 1
    if t[0] in "不未勿别否":
        return -1
    return 0


def core(s):
    """去掉情态词与否定前缀，留下核心概念（「暂不套袋」→「套袋」，「不达标」→「达标」）。"""
    t = norm(s)
    for k in ("应当", "应该", "可以", "宜", "需", "要", "将", "把", "对", "在"):
        t = t.replace(k, "")
    for k in sorted(NEG, key=len, reverse=True):
        if t.startswith(k):
            t = t[len(k):]
            break
    return t


def local_polarity(text, core_text):
    """核心片段在输出中出现的位置，前面 3 个字里有没有否定词。"""
    idx = text.find(core_text)
    if idx < 0:
        return 0
    pre = text[max(0, idx - 3):idx]
    return -1 if any(ch in pre for ch in "不未勿别") or "暂" in pre else 1


def lcs(a, b):
    best = 0
    for i in range(len(a)):
        for j in range(len(b)):
            k = 0
            while i + k < len(a) and j + k < len(b) and a[i + k] == b[j + k]:
                k += 1
            best = max(best, k)
    return best


def _is_bare_confirm(t):
    return t in ("是", "对", "否", "不是", "可以", "能", "不可以", "不能", "行", "不行")


def judge(got, answer, answer_set=None):
    """返回 (是否正确, 判定说明)。answer_set 只用于识别二项闭集。"""
    g_raw, a_raw = str(got or ""), str(answer or "")
    g, a = norm(g_raw), norm(a_raw)
    if not g:
        return False, "空输出"
    if g == a:
        return True, "完全一致"

    pa = polarity(a_raw)
    pg = polarity(g_raw)

    # 确认词：是/否/可以/不可以，只对是非型题目有效
    if _is_bare_confirm(g) and pa != 0:
        return (pg == pa), f"确认词「{g_raw}」对极性 {pa}"

    # 标准是长短语：按覆盖率 + 最长公共子串（近似判定，报告里要标「近似」）
    if len(core(a)) >= 8:
        c = core(a)
        cover = sum(1 for ch in set(c) if ch in g) / max(len(set(c)), 1)
        ok = cover >= 0.6 and lcs(c, g) >= 3 and (pa == 0 or local_polarity(g, c[:3]) != -pa)
        return ok, f"长短语覆盖率 {cover:.2f}，LCS {lcs(c, g)}（近似）"

    # 常规：核心片段出现在输出里，且局部极性一致
    ca = core(a)
    if not ca:                       # 「不达标」这类，核心已被剥离
        return (a in g and pg == pa), f"整词包含，极性 {pg}/{pa}"
    if ca in g:
        lp = local_polarity(g, ca)
        if pa == 0:
            return (lp != -1), f"核心片段一致，局部极性 {lp}"
        return (lp == pa), f"核心片段一致，局部极性 {lp} / 标准 {pa}"
    return False, "核心片段不一致"


NUM_UNIT_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(天|日|℃|cm|mm|m|kg|g|%|倍|次|月)")
_UNIT_FIX = [("厘米", "cm"), ("毫米", "mm"), ("千克", "kg"), ("公斤", "kg"),
             ("日", "天"), ("％", "%")]


def _num_pairs(s):
    t = str(s or "")
    for a, b in _UNIT_FIX:
        t = t.replace(a, b)
    return [(float(n), u) for n, u in NUM_UNIT_RE.findall(t)]


def judge_number(got, key):
    """数字回忆判分：输出里是否出现「关键数字+单位」。

    key 形如 '20天' / '3.5mm'，只比数值与单位，不管前后文。
    返回 (是否正确, 说明)。
    """
    m = re.fullmatch(r"([\d.]+)(天|日|℃|cm|mm|m|kg|g|%|倍|次|月)", str(key or ""))
    if not m:
        return False, "关键值格式不对"
    want = (float(m.group(1)), "天" if m.group(2) == "日" else m.group(2))
    pairs = _num_pairs(got)
    for n, u in pairs:
        if abs(n - want[0]) < 1e-9 and u == want[1]:
            return True, f"命中 {n}{u}"
    return False, f"未见 {key}（输出里的数字：{[f'{n:g}{u}' for n, u in pairs][:5]}）"


LETTERS = "ABCDEFGH"
# 「A或B」「A/B」「A和B」这类含糊/多选，直接拒绝
MULTI_RE = re.compile(r"[A-H]\s*[或是/、和与+]\s*[A-H]")
NEG_HEAD = ("不是", "不对", "否", "不选", "不能选", "不应当选", "都不", "均不", "以上都不")
# 否定落在字母上：「A不对」「A不是正确答案」「不要选A」「不选A」「排除A」
NEG_LETTER_RE = re.compile(
    r"(?:不|别|勿|不要|不能|不应|不得|无需)\s*选\s*[A-H]"
    r"|[A-H]\s*(?:不对|不是|非|错|不合适|不正确)"
    r"|不是\s*[A-H]|排除\s*[A-H]")
# 只允许「答案/选/是 + 单个字母 + 选项」这种明确写法
LETTER_WRAPPERS = ("正确答案", "答案", "选项", "选择", "我选", "应选", "选", "应为", "是", "为")


def _letter_only(g):
    """去掉「答案/选/是」等包装词后，是否只剩一个合法字母。"""
    tmp = g
    for w in LETTER_WRAPPERS:
        tmp = tmp.replace(w, "")
    m = re.fullmatch(r"([A-H])", tmp)
    return m.group(1) if m else None


def judge_option(got, options, strict=True):
    """选择题判分：只接受「明确的单个字母」或「完整选项原文」。

    返回 (选项, 状态)，状态取值：
        ok        明确选中了某个选项
        empty     空输出
        negated   否定式回答（「不是白粉病」「A不对」「不要选A」）
        multi     多选/含糊（「AB」「A或B」「A、B」）
        conflict  字母与选项原文指向不同选项
        none      认不出/不明确

    规则（2026-11-21 第三轮验收后再次收紧）：
        1. 完整等于某选项 → ok
        2. 否定（句首否定词，或否定落在字母上）→ negated
        3. 多个字母或「A或B」→ multi
        4. 字母必须**单独出现**（允许「选A」「答案是A」「A选项」包装），
           夹在句子里的字母不认（如「A不对」「我觉得是A但不确定」）
        5. strict=True 时只接受完整选项、明确字母或字母与完整选项一致；
           候选词出现在解释、猜测或否定句中不算明确答案。
    """
    g = norm(got)
    if not g or not options:
        return None, "empty"

    # 1. 完整等于某选项
    for o in options:
        if norm(o) == g:
            return o, "ok"

    # 1.5 letter + the full option text (strict equality)
    for _i, _o in enumerate(options):
        if g == LETTERS[_i] + norm(_o):
            return _o, "ok"

    # 2. 否定：句首，或否定落在字母上
    if any(g.startswith(k) for k in NEG_HEAD) or NEG_LETTER_RE.search(g):
        return None, "negated"

    # 3. 多选/含糊
    letters = {c for c in g if c in LETTERS}
    if len(letters) > 1 or MULTI_RE.search(g):
        return None, "multi"

    # 4. 文本包含（先算命中，再决定字母是否冲突）
    hits = []
    for o in options:
        no = norm(o)
        if no and no in g:
            if local_polarity(g, no) == -1:
                return None, "negated"
            hits.append(o)

    # 5. 字母必须单独出现；夹在句中时，只允许用来判断「冲突」或「一致」
    if len(letters) == 1:
        letter = next(iter(letters))
        ch = _letter_only(g)
        idx = LETTERS.index(letter)
        if idx >= len(options):
            return None, "none"
        letter_option = options[idx]
        if ch is not None:
            letter_choice = letter_option
        else:
            if len(hits) > 1:
                return None, "conflict"
            if hits:
                if norm(letter_option) != norm(hits[0]):
                    return None, "conflict"
                rest = g[1:] if g.startswith(letter) else g
                rest = rest.replace(norm(hits[0]), "", 1)
                if rest:
                    return None, "none"
                return hits[0], "ok"
            return None, "none"
    else:
        letter_choice = None

    if len(hits) > 1:
        return None, "multi"

    if letter_choice and hits:
        if norm(letter_choice) != norm(hits[0]):
            return None, "conflict"
        return letter_choice, "ok"
    if letter_choice:
        return letter_choice, "ok"
    if len(hits) == 1:
        if strict:
            # 完整选项已在入口接受；剩余文本是解释、猜测等附加内容。
            return None, "none"
        return hits[0], "ok"
    return None, "none"
