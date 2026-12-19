# -*- coding: utf-8 -*-
from service.common.pipeline import update_stage, get_stage, clear_stage, review_relationship_facts
from service.bazi.engine import analyze_bazi_interaction, build_bazi_hehun_prompt, build_bazi_partner_choice_prompt
from service.ziwei.engine import build_ziwei_hehun_prompt, build_ziwei_partner_choice_prompt


def test_stage_pipeline():
    case_id = "test_case_123"
    res = update_stage(case_id, "needs_diagnosis")
    assert res["stage"] == "needs_diagnosis"
    assert "核心需求" in res["title"]

    got = get_stage(case_id)
    assert got["stage"] == "needs_diagnosis"

    cleared = clear_stage(case_id)
    assert cleared["cleared"] is True


def test_fact_review_blocking():
    signals = [
        {
            "topic": "异地情况",
            "question": "你们目前是否属于异地相处？",
            "fact_key": "is_long_distance",
            "impact": "high",
            "kind": "fact"
        }
    ]
    # 事实缺失，应当返回 ask 阻断
    rev1 = review_relationship_facts(signals, {})
    assert rev1["status"] == "ask"
    assert rev1["fact_key"] == "is_long_distance"

    # 事实模糊，应当返回 clarify 澄清
    rev2 = review_relationship_facts(signals, {"is_long_distance": "好像是吧不太确定"})
    assert rev2["status"] == "clarify"

    # 事实确认，放行 ready
    rev3 = review_relationship_facts(signals, {"is_long_distance": "是的，目前在不同城市"})
    assert rev3["status"] == "ready"


def test_bazi_interaction_blind_chuan():
    # 模拟两张盘，夫妻宫 子 与 未 相穿
    c1 = {
        "day": {"gan": "甲", "zhi": "子"},
        "year": {"gan": "丙", "zhi": "寅"}
    }
    c2 = {
        "day": {"gan": "己", "zhi": "未"},
        "year": {"gan": "辛", "zhi": "卯"}
    }
    interaction = analyze_bazi_interaction(c1, c2)
    assert any("穿害" in r for r in interaction["spouse_palace_interaction"])
    assert any("天干五合" in r for r in interaction["day_master_interaction"])


def test_bazi_prompt_isolation():
    # 验证八字 Prompt 绝不含紫微斗数词汇
    p = build_bazi_hehun_prompt(
        question="两人明年适合结婚吗？",
        my_chart_str="甲子 丙寅 甲子 乙丑",
        peer_chart_str="乙丑 戊辰 己未 丁卯",
        school="blind"
    )
    assert "盲派" in p
    assert "配偶宫" in p
    assert "夫妻宫化忌" not in p
    assert "天府" not in p
    assert "三方四正" not in p


def test_ziwei_prompt_isolation():
    # 验证紫微斗数 Prompt 绝不含八字十神日主词汇
    p = build_ziwei_hehun_prompt(
        question="两人适合结婚吗？",
        my_chart_json='{"palaces": {"命宫": "紫微天府"}}',
        peer_chart_json='{"palaces": {"命宫": "七杀"}}'
    )
    assert "紫微斗数" in p
    assert "日主" not in p
    assert "喜用神" not in p
