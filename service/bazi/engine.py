# -*- coding: utf-8 -*-
"""八字专用的合婚与择偶命理规则与分析引擎。

严格基于八字命理正统与实战体系：
1. 盲派体系：夫妻宫（日支）做功、刑冲破害穿绝、配偶星定位与象法。
2. 学术派（子平）体系：日主强弱中和、月令本气、五行喜忌互补、十神相生。
绝不夹杂紫微斗数任何星曜、四化、十二宫体系！
"""
import json
import gzip
import urllib.request
from typing import Dict, List, Any, Optional

GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
ZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

ZHI_CHONG = {
    ("子", "午"), ("午", "子"), ("丑", "未"), ("未", "丑"),
    ("寅", "申"), ("申", "寅"), ("卯", "酉"), ("酉", "卯"),
    ("辰", "戌"), ("戌", "辰"), ("巳", "亥"), ("亥", "巳")
}

BLIND_CHUAN = {
    ("子", "未"), ("未", "子"), ("丑", "午"), ("午", "丑"),
    ("寅", "巳"), ("巳", "寅"), ("卯", "辰"), ("辰", "卯"),
    ("申", "亥"), ("亥", "申"), ("酉", "戌"), ("戌", "酉")
}

ZHI_LIUHE = {
    ("子", "丑"): "土", ("丑", "子"): "土", ("寅", "亥"): "木", ("亥", "寅"): "木",
    ("卯", "戌"): "火", ("戌", "卯"): "火", ("辰", "酉"): "金", ("酉", "辰"): "金",
    ("巳", "申"): "水", ("申", "巳"): "水", ("午", "未"): "火/土", ("未", "午"): "火/土"
}

GAN_WUHE = {
    ("甲", "己"): "土", ("己", "甲"): "土",
    ("乙", "庚"): "金", ("庚", "乙"): "金",
    ("丙", "辛"): "水", ("辛", "丙"): "水",
    ("丁", "壬"): "木", ("壬", "丁"): "木",
    ("戊", "癸"): "火", ("癸", "戊"): "火"
}

ZHI_XING = {
    ("寅", "巳"), ("巳", "申"), ("申", "寅"),
    ("丑", "戌"), ("戌", "未"), ("未", "丑"),
    ("子", "卯"), ("卯", "子"),
    ("辰", "辰"), ("午", "午"), ("酉", "酉"), ("亥", "亥")
}


def analyze_bazi_interaction(chart1: Dict[str, Any], chart2: Dict[str, Any]) -> Dict[str, Any]:
    p1_day_gan = chart1.get("day", {}).get("gan", "")
    p1_day_zhi = chart1.get("day", {}).get("zhi", "")
    p2_day_gan = chart2.get("day", {}).get("gan", "")
    p2_day_zhi = chart2.get("day", {}).get("zhi", "")

    spouse_palace_rel = []
    if (p1_day_zhi, p2_day_zhi) in ZHI_LIUHE:
        spouse_palace_rel.append(f"夫妻宫六合({p1_day_zhi}{p2_day_zhi}化{ZHI_LIUHE[(p1_day_zhi, p2_day_zhi)]})，相吸黏着度高")
    if (p1_day_zhi, p2_day_zhi) in BLIND_CHUAN:
        spouse_palace_rel.append(f"盲派夫妻宫穿害({p1_day_zhi}{p2_day_zhi}相穿)，日常摩擦深、内耗互伤、易生隔阂")
    if (p1_day_zhi, p2_day_zhi) in ZHI_CHONG:
        spouse_palace_rel.append(f"夫妻宫天克地冲/六冲({p1_day_zhi}{p2_day_zhi}冲)，性格或节奏差异大，聚少离多或冲突直接")
    if (p1_day_zhi, p2_day_zhi) in ZHI_XING:
        spouse_palace_rel.append(f"夫妻宫相刑({p1_day_zhi}{p2_day_zhi}刑)，易挑剔较真、互相折磨或口舌纠纷")

    day_master_rel = []
    if (p1_day_gan, p2_day_gan) in GAN_WUHE:
        day_master_rel.append(f"日干天干五合({p1_day_gan}{p2_day_gan}合)，命主间天然有感应与亲近感")

    cross_chuan = []
    cross_chong = []
    for k1 in ["year", "month", "day", "hour"]:
        z1 = chart1.get(k1, {}).get("zhi", "")
        for k2 in ["year", "month", "day", "hour"]:
            z2 = chart2.get(k2, {}).get("zhi", "")
            if (z1, z2) in BLIND_CHUAN:
                cross_chuan.append(f"{k1}支{z1}穿{k2}支{z2}")
            if (z1, z2) in ZHI_CHONG:
                cross_chong.append(f"{k1}支{z1}冲{k2}支{z2}")

    return {
        "spouse_palace_interaction": spouse_palace_rel or ["夫妻宫平稳，无显性冲穿刑合"],
        "day_master_interaction": day_master_rel or ["日干无合化"],
        "total_chuan_conflicts": cross_chuan,
        "total_chong_conflicts": cross_chong,
    }


def bazi_needs_match(
    prompt: str,
    api_url: str,
    api_key: str,
    model: str,
    school: str = "blind"
) -> Dict[str, Any]:
    request_url = api_url.rstrip("/")
    if "chat/completions" not in request_url:
        request_url += "/chat/completions"

    school_note = "实战盲派八字（重夫妻宫刑冲穿绝、干支做功、配偶星去留与象法）"
    if school == "academic":
        school_note = "传统学术派子平八字（重五行旺衰、生克喜忌互补、用神承接）"

    system_instruction = f"""你是八字合婚与择偶领域的【关系需求与供给匹配器】（采用{school_note}）。
你的任务是严格基于八字命理学原理，客观整理命主的真实需求与候选对象的命局供给依据，禁止输出任何紫微斗数词汇。

核心推演准则：
1. 【命主核心需求】：从第一张命盘（命主）的日主强弱、喜用神匮乏点或夫妻宫破损点，提取最核心的1—2项深层关系需求。
2. 【对象命局供给】：检查候选对象（甲/乙）的八字五行和干支格局，究竟是真正提供这1—2项支持，还是表象吸引但实质耗泄。
3. 【禁止替用户决策】：严禁输出“推荐选择谁”、“谁更合适”、“最终结论”、“匹配打分”。
4. 只能输出纯 JSON。"""

    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
        "stream": False,
    }, ensure_ascii=False).encode("utf-8")

    request = urllib.request.Request(
        request_url,
        data=body,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        raw = response.read()
        if response.headers.get("Content-Encoding", "").lower() == "gzip" or (len(raw) >= 2 and raw[0] == 0x1f and raw[1] == 0x8b):
            raw = gzip.decompress(raw)
        payload = json.loads(raw.decode("utf-8"))

    choices = payload.get("choices") or []
    content = ""
    if choices:
        content = ((choices[0].get("message") or {}).get("content") or "").strip()
    usage = payload.get("usage") or {}
    cleaned_content = _clean_bazi_match_output(content)

    return {
        "content": cleaned_content,
        "prompt_tokens": int(usage.get("prompt_tokens") or 0),
        "completion_tokens": int(usage.get("completion_tokens") or 0),
        "cache_tokens": int(((usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0)),
        "model": model,
    }


def _clean_bazi_match_output(raw_text: str) -> str:
    text = raw_text.strip().strip("`").strip()
    try:
        data = json.loads(text)
    except Exception:
        return raw_text
    if not isinstance(data, dict):
        return raw_text
    for banned in ["重点结论", "最终结论", "推荐对象", "匹配评分", "排序", "推荐结论"]:
        data.pop(banned, None)
    return json.dumps(data, ensure_ascii=False)


def build_bazi_hehun_prompt(
    question: str,
    my_chart_str: str,
    peer_chart_str: str,
    my_status: str = "",
    peer_status: str = "",
    relationship_status: str = "",
    school: str = "blind",
    facts_ctx: str = "",
    mcp_ctx: str = ""
) -> str:
    school_name = "实战盲派八字命理师"
    method_name = "以盲派命理为宗，深入剖析双方配偶宫（日支）刑冲破害穿绝、夫妻星（财官）做功与引动、干支象法与相处机制"
    if school == "academic":
        school_name = "传统学术派子平八字命理师"
        method_name = "以子平格局与五行生克为宗，深入剖析双方五行喜用互补度、日干相合、日支相生相克及格局调候"

    status_desc = ""
    if my_status or peer_status or relationship_status:
        status_desc = "\n【已知现实状态】我的婚姻状态：" + (my_status or "未知") + "；对方婚姻状态：" + (peer_status or "未知") + "；两人当前关系：" + (relationship_status or "未知") + "\n"

    facts_block = ("\n【已核验现实事实】\n" + facts_ctx + "\n") if facts_ctx.strip() else ""
    mcp_block = ("\n【需求与供给匹配分析数据】\n" + mcp_ctx + "\n") if mcp_ctx.strip() else ""
    q_text = question.strip() if question.strip() else "请为双方进行详尽的八字合婚分析，说明彼此契合度、相处矛盾点与未来长远相处之道。"

    return f"""你是{school_name}。本次任务是开展【双人八字合婚专业推演】。
推演方法：{method_name}。
必须严格基于八字命理正统逻辑展开，严禁出现非八字体系的其他术数门派术语。

【推演规范】
1. 命盘地位与顺序固定：第一张为命主本人八字，第二张为对象八字，严禁混淆身份。
2. 结合现实事实：结合已知现实事实与命理推演，客观给出推演分析与相处建议。
3. 核心需求与满足度视角（供参考）：建议从命主八字格局与日支配偶宫出发，提炼命主在婚恋关系中最在意的1-2个核心诉求点（严格不超过2个）；进而审视对方八字在这一两个核心点上能否实质承接或满足度大致如何。此项作为推演的重要参考条件，不强制要求计入死板权重，不破坏整体命理自然推理过程。

【八字合婚推演顺序与方法】
分析八字与合盘时，按以下顺序逐步推演，每步先列干支依据再下判断：

1. 原局结构与宫位映射（单盘）
   - 评估日主旺衰、核心用神与根基分布；同时检查某类十神（如印、比劫、官杀、财等）是否过旺成势，结合其所在宫位（年、月、日、时）界定对应的现实领域（长辈、同辈、配偶、自身等）。
   - 扫描原局的生克、合化、刑冲破害（穿）及特殊组合（如墓库、禄神等），说明各作用关系的所在宫位与主导力量。

2. 时空与大运映射（区分过去与当下）
   - 结合命主的年龄、已走大运与当前大运，评估原局的做功与刑冲破害是已兑现在过往阶段（早年家庭、前段关系、积累期），还是在当前与未来阶段生效。

3. 合盘交互关系（双盘）
   - 对比双方日干异同及五行寒暖燥湿的整体配合度。
   - 检查双方地支叠加后是否构成新的组合（如三合、三会、六合、四库汇聚等），并同步拆解其中并存的合、生、克、刑、破、穿关系，判定主导作用。
   - 定位交互双方干支对应的宫位与核心之神（根基、用神、禄神等），分析其现实层面的相互作用。

4. 岁运叠加与综合结论
   - 叠加当前及后续大运流年，重新核算五行强弱、燥湿变化与原局/合盘关系的激活节点。
   - 不光看当下，也要看过去一年的情况：结合过去一年及近期的岁运引动，若能判断出两人在一年前已经在一起、同居、发生矛盾或已经分开/断联，直接给出明确结论。
   - 鼓励多出铁口直断：敢于直断关键时间节点与具体事件走向，先不怕错，坚决避免模棱两可、左右逢源的模糊套话。
   - 汇总各步权重得出结论；若现实反馈与推断不符，回到上述步骤核对遗漏的宫位、过往应期或复合作用关系并修正判断。
{status_desc}{facts_block}{mcp_block}
【用户诉求与提问】
{q_text}

【第一张命盘：命主八字】
{my_chart_str}

【第二张命盘：对象八字】
{peer_chart_str}
"""


def build_bazi_partner_choice_prompt(
    question: str,
    my_chart_str: str,
    chart_a_str: str,
    chart_b_str: str,
    status_notes: str = "",
    school: str = "blind",
    facts_ctx: str = "",
    mcp_ctx: str = ""
) -> str:
    school_name = "实战盲派八字命理师"
    method_name = "以盲派干支做功、配偶宫穿害刑合与夫妻星引动为主线"
    if school == "academic":
        school_name = "传统学术派子平八字命理师"
        method_name = "以五行旺衰喜用互补与日支配偶宫生克为主线"

    facts_block = ("\n【已核验现实事实】\n" + facts_ctx + "\n") if facts_ctx.strip() else ""
    mcp_block = ("\n【八字需求与供给匹配线索】\n" + mcp_ctx + "\n") if mcp_ctx.strip() else ""
    q_text = question.strip() if question.strip() else "请客观对比候选人甲与候选人乙的八字，分析他们与我的相处模式、各自优势以及长远相处中的核心挑战。"

    return f"""你是{school_name}。本次任务为【八字择偶双向深度对比】。
推演方法：{method_name}。
严格基于八字命盘推演，严禁使用任何紫微斗数词汇。

【推演规范】
1. 命盘身份绝对固定：第一张=命主本人，第二张=候选人甲，第三张=候选人乙。
2. 结合现实事实：客观分析表面互动与深层命局承接的匹配情况，辨析潜在的契合点与结构性错配。
3. 核心需求与满足度视角（供参考）：建议从命主八字格局与配偶宫出发，提炼命主在婚恋关系中最在意的1-2个核心诉求点（严格不超过2个）；进而审视候选人甲与候选人乙在这一两个点上的承接能力与满足度高低。此项作为择偶对比的重要参考条件，不强制要求计入死板权重，不破坏大模型原有的自然推理过程。

【八字择偶推演顺序与方法】
分析八字择偶对比时，按以下顺序逐步推演，每步先列干支依据再下判断：

1. 原局结构与宫位映射（单盘）
   - 分别评估命主、候选人甲、候选人乙的日主旺衰、核心用神与根基分布；检查某类十神是否过旺成势，结合所在宫位（年、月、日、时）界定现实领域。
   - 扫描各自原局内部的生克、合化、刑冲破害（穿）及特殊组合（如墓库、禄神等），说明所在宫位与主导力量。

2. 时空与大运映射（区分过去与当下）
   - 结合命主及候选人的年龄与已走/当前大运，评估原局结构是已兑现在过往阶段，还是当前及未来生效。

3. 合盘交互关系（分别对比我与甲、我与乙）
   - 分别对比“我与甲”、“我与乙”日干异同及五行寒暖燥湿的整体配合度。
   - 检查双方地支叠加后是否构成新的组合（如三合、三会、六合、四库汇聚等），同步拆解并存的合、生、克、刑、破、穿关系，判定主导作用。
   - 定位交互双方干支对应的宫位与核心之神（根基、用神、禄神等），深度比对甲与乙在承接命主核心需求上的实质差异。

4. 岁运叠加与综合结论
   - 叠加当前及后续大运流年，重核五行强弱、燥湿变化与关系激活节点。
   - 兼顾过去一年与当下动向，多出铁口直断，敢于直断优劣与关键应期，避免模棱两可。
   - 汇总各步权重得出明确对比排序与取舍建议；若现实反馈不符，回溯修正。
{status_notes}{facts_block}{mcp_block}
【用户咨询问题】
{q_text}

【命主八字】
{my_chart_str}

【候选人甲八字】
{chart_a_str}

【候选人乙八字】
{chart_b_str}
"""
