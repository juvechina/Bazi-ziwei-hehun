# -*- coding: utf-8 -*-
"""紫微斗数合婚与择偶命理规则与分析引擎。

严格基于紫微斗数命理正统体系：
1. 十二宫位结构：命宫、夫妻宫、福德宫、官禄宫等及其三方四正。
2. 十四主星与吉煞星曜组合。
3. 四化飞星机制：化禄、化权、化科、化忌与双盘互飞。
绝不夹杂任何八字四柱干支、十神、日主生克体系！
"""
import json
import gzip
import urllib.request
from typing import Dict, List, Any, Optional


def ziwei_needs_match(
    prompt: str,
    api_url: str,
    api_key: str,
    model: str
) -> Dict[str, Any]:
    request_url = api_url.rstrip("/")
    if "chat/completions" not in request_url:
        request_url += "/chat/completions"

    system_instruction = """你是紫微斗数合婚与择偶领域的【宫位星曜需求匹配器】。
你的任务是严格基于紫微斗数星盘结构，客观梳理命主的情感需求与候选对象的宫星供给，禁止夹杂八字命理术语。

核心推演准则：
1. 【命主核心需求】：从第一张命盘（命主）的命宫星曜特质、福德宫精神寄托或夫妻宫期待，提取命主在亲密关系中最渴望满足的1—2项核心功能。
2. 【对象宫星供给】：检查候选对象（甲/乙）的命盘星曜气场、夫妻宫互照及四化飞化，能否稳定承接命主的这项诉求。
3. 【禁止武断决策】：严禁输出“推荐选择谁”、“谁更合适”、“最终结论”、“匹配打分”。
4. 只能输出合法 JSON。"""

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

    cleaned = _clean_ziwei_match_output(content)
    return {
        "content": cleaned,
        "prompt_tokens": int(usage.get("prompt_tokens") or 0),
        "completion_tokens": int(usage.get("completion_tokens") or 0),
        "cache_tokens": int(((usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0)),
        "model": model,
    }


def _clean_ziwei_match_output(raw_text: str) -> str:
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



def build_ziwei_hehun_prompt(
    question: str,
    my_chart_json: str,
    peer_chart_json: str,
    my_status: str = "",
    peer_status: str = "",
    relationship_status: str = "",
    facts_ctx: str = "",
    mcp_ctx: str = ""
) -> str:
    school_name = "资深紫微斗数命理大师"
    method_name = "基于双方紫微斗数命盘，深入考察双方命宫主星性格共鸣、夫妻宫与福德宫互动承接、三方四正吉煞星曜配合，以及双方生年与大限四化对彼此命盘的引动（双盘互飞）"

    status_desc = ""
    if my_status or peer_status or relationship_status:
        status_desc = "\n【已知现实状态】我的婚姻状态：" + (my_status or "未知") + "；对方婚姻状态：" + (peer_status or "未知") + "；两人当前关系：" + (relationship_status or "未知") + "\n"

    facts_block = ("\n【已核验现实事实】\n" + facts_ctx + "\n") if facts_ctx.strip() else ""
    mcp_block = ("\n【需求与供给匹配分析数据】\n" + mcp_ctx + "\n") if mcp_ctx.strip() else ""
    q_text = question.strip() if question.strip() else "请为双方进行详尽的紫微斗数合婚分析，说明彼此契合度、相处矛盾点与未来长远相处之道。"

    return f"""你是{school_name}。本次任务是开展【双人紫微斗数合婚专业推演】。
推演方法：{method_name}。
严格基于紫微斗数体系推演，严禁出现非紫微斗数体系的其他术数门派术语。

【推演规范】
1. 命盘地位与顺序固定：第一张为命主本人紫微斗数，第二张为对象紫微斗数，严禁混淆身份。
2. 聚焦关系动力：深入推演两人的性格磨合点、现实阻力、金钱与事业互助能力、情感长久稳定性。
3. 区分命理可能性与现实环境：结合已知现实事实，给出落地、温和、克制且有建设性的相处建议。
4. 核心需求与满足度视角（供参考）：建议从命主命宫星情、夫妻宫与福德宫特质出发，提炼命主在亲密关系中最在意的1-2个核心诉求点（严格不超过2个，如精神共鸣、安全依恋、自主包容等）；进而审视对方星曜与四化在这一两个核心点上能否实质承接或满足度大致如何。此项作为合婚的重要参考条件，不强制要求计入死板权重，不破坏大模型原有的自然推理过程。
{status_desc}{facts_block}{mcp_block}
【用户诉求与提问】
{q_text}

【第一张命盘：命主紫微斗数】
{my_chart_json}

【第二张命盘：对象紫微斗数】
{peer_chart_json}
"""


def build_ziwei_partner_choice_prompt(
    question: str,
    my_chart_json: str,
    chart_a_str: str,
    chart_b_str: str,
    status_notes: str = "",
    facts_ctx: str = "",
    mcp_ctx: str = ""
) -> str:
    school_name = "资深紫微斗数命理大师"
    method_name = "以命主命宫与福德宫星曜需求为主线，对比候选人甲与乙夫妻宫星曜组合的承接差异，以及双方生年四化飞入命主命盘的引动不同"

    facts_block = ("\n【已核验现实事实】\n" + facts_ctx + "\n") if facts_ctx.strip() else ""
    mcp_block = ("\n【紫微斗数需求与供给匹配线索】\n" + mcp_ctx + "\n") if mcp_ctx.strip() else ""
    q_text = question.strip() if question.strip() else "请客观对比候选人甲与候选人乙的紫微斗数，分析他们与我的相处模式、各自优势以及长远相处中的核心挑战。"

    return f"""你是{school_name}。本次任务为【紫微斗数择偶双向深度对比】。
推演方法：{method_name}。
严格基于紫微斗数体系推演，严禁使用任何八字词汇。

【推演规则】
1. 命盘身份绝对固定：第一张=命主本人，第二张=候选人甲，第三张=候选人乙。
2. 核心比对逻辑（供参考）：优先提炼命主在亲密关系中最在意的1-2个核心星情/情感诉求（严格不超过2个），再分别检验候选人甲与候选人乙在这一两个点上的承接能力与满足度高低。此维度作为择偶对比的重要参考条件，不强制要求固化权重，不干扰你对全盘星曜与四化互飞的整体自然推演。
3. 区分表面吸引与深层供给：吉星会照多、感情热烈，并不等于适合长远婚姻；重点揭示甲与乙分别潜藏的星曜结构性错配。
{status_notes}{facts_block}{mcp_block}
【用户咨询问题】
{q_text}

【命主紫微斗数】
{my_chart_json}

【候选人甲紫微斗数】
{chart_a_str}

【候选人乙紫微斗数】
{chart_b_str}
"""
