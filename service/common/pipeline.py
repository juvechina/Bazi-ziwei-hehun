# -*- coding: utf-8 -*-
"""通用关系推演阶段管理与通用事实核验。

本模块属于命理中立层（Agnostic），不包含任何八字或紫微斗数的特定命理术语。
供八字合婚择偶与紫微斗数合婚择偶共同调度生命周期。
"""
import threading
from typing import Dict, List, Optional, Any

_stage_lock = threading.Lock()
_stages: Dict[str, Dict[str, Any]] = {}

STAGE_LABELS = {
    "chart_reading": ("正在读取命盘", "命理师正在整理本次解读所需的命盘资料。"),
    "relationship_scan": ("正在分析关系互动", "命理师正在查看双方命盘之间的互动、承接与冲突。"),
    "needs_diagnosis": ("正在判断命主核心需求", "命理师正在识别命主在关系中最需要被满足的部分。"),
    "supply_matching": ("正在检查对方能否提供命主所需", "命理师正在比较对方的实际供给与命主的核心需求。"),
    "reality_review": ("正在核验现实关系信息", "命理师正在检查可能影响判断的现实背景。"),
    "final_analysis": ("正在整理最终解读", "命理师正在把命盘互动与需求匹配整理成结论。"),
    "completed": ("解读准备完成", "正在进入正式解读。"),
}


def stage_payload(case_id: str, stage: str, detail: str = "") -> dict:
    title, description = STAGE_LABELS.get(
        stage, ("正在处理这次解读", "命理师正在整理相关信息，请稍候。")
    )
    return {
        "case_id": case_id,
        "stage": stage if stage in STAGE_LABELS else "processing",
        "title": title,
        "description": detail.strip() or description,
    }


def update_stage(case_id: str, stage: str, detail: str = "") -> dict:
    case_id = case_id.strip()
    stage = stage.strip()
    if not case_id:
        raise ValueError("case_id is required")
    if stage not in STAGE_LABELS:
        raise ValueError(f"unsupported relationship stage: {stage}")
    payload = stage_payload(case_id, stage, detail)
    with _stage_lock:
        _stages[case_id] = payload
    return payload


def get_stage(case_id: str) -> dict:
    case_id = case_id.strip()
    with _stage_lock:
        payload = _stages.get(case_id)
    if payload is None:
        return stage_payload(case_id, "chart_reading")
    return dict(payload)


def clear_stage(case_id: str) -> dict:
    with _stage_lock:
        _stages.pop(case_id.strip(), None)
    return {"case_id": case_id.strip(), "cleared": True}


def review_relationship_facts(signals: List[Dict[str, Any]], facts: Dict[str, Any]) -> dict:
    """审核命理模型标出的现实事实疑点；不解盘、不评分、不替用户决策。

    中立阻断逻辑：
    1. 严重影响结论的客观事实（异地、婚史、育儿计划、家庭阻力等）未确认时，返回 ask 阻断。
    2. 用户模糊回答（“可能/应该/不知道”）返回 clarify 追问。
    3. 全部落定后返回 ready，放行进入最终模型流式输出。
    """
    optional = None
    open_question_answered = False
    openings = [
        "我想把这段关系的现实情况再看清一点，方便的话，告诉我实际发生了什么。",
        "命盘只能提示可能性，现实中的经历更重要。我换个具体问题确认一下。",
        "这个细节可能会影响后面的判断，你按自己的情况回答就好，不必迎合任何结论。",
        "我注意到这里还有一个需要分开的现实因素，我们先把它确认清楚。",
    ]
    opening_index = 0
    for signal in signals or []:
        topic = str(signal.get("topic", "")).strip()
        question = str(signal.get("question", "")).strip()
        fact_key = str(signal.get("fact_key", topic)).strip()
        impact = str(signal.get("impact", "high")).strip().lower()
        if not topic or not question or impact not in {"high", "medium", "critical"}:
            continue
        value = facts.get(fact_key)
        if str(value).strip() == "__skip__":
            continue
        if value is None or not str(value).strip():
            options = []
            if "是否" in question or question.endswith(("吗？", "吗?")):
                options = [{"value": "yes", "label": "是"}, {"value": "no", "label": "否"}]
            required = str(signal.get("kind", "fact")).lower() == "fact" and impact in {"high", "critical"}
            kind = str(signal.get("kind", "fact")).lower()
            opening = openings[(sum(ord(ch) for ch in fact_key) + opening_index) % len(openings)]
            opening_index += 1
            response = {
                "status": "ask",
                "topic": topic,
                "question": question[:80],
                "fact_key": fact_key,
                "options": options,
                "allow_free_text": True,
                "required": required,
                "opening": opening,
                "why": str(signal.get("why", "这个信息会帮助我把命盘倾向和你的真实经历放在一起看。"))[:80],
            }
            if required:
                return response
            if optional is None:
                optional = response
            continue
        if fact_key == "__open_questions__":
            open_question_answered = True
            continue

        text = str(value).strip()
        ambiguous = any(word in text for word in ("不确定", "不知道", "应该", "可能", "大概", "好像"))
        if ambiguous:
            clarify = str(signal.get("clarify", question)).strip()
            clarify_openings = [
                "我明白了，不过这点还不够确定。为了避免误判，我再把问题说具体一点。",
                "谢谢你补充。这里如果只是猜测，我不想直接当成事实，我们再确认一下。",
                "收到，我会保留这份不确定性。最后再核对一个关键细节。",
            ]
            return {
                "status": "clarify",
                "topic": topic,
                "question": clarify[:80],
                "fact_key": fact_key,
                "options": [{"value": "yes", "label": "是"}, {"value": "no", "label": "否"}] if ("是否" in clarify or clarify.endswith(("吗？", "吗?"))) else [],
                "allow_free_text": True,
                "required": True,
                "opening": clarify_openings[len(text) % len(clarify_openings)],
                "why": "这个信息会影响后续的综合判断。",
            }
    if optional is not None:
        return optional
    return {"status": "ready"}
