#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""八字与紫微斗数 合婚/择偶 独立 MCP 服务端。

功能亮点：
1. 术数体系严格物理隔离：
   - 八字合婚/择偶工具（bazi_hehun_*）：基于四柱干支、夫妻宫刑冲穿绝合、五行喜忌与盲派/子平体系。
   - 紫微斗数合婚/择偶工具（ziwei_hehun_*）：基于十二宫位、星曜组合、四化飞星与双盘互飞。
   - 两者从 Prompt、匹配引擎到参数校验完全独立，严防命理术语混淆。
2. 完整推演流水线：
   - 阶段管理（stage_update / stage_get / stage_clear）
   - 现实事实核验与中立阻断（fact_review）
   - 关系需求与供给中立扫描（needs_match）
   - 正式合婚/择偶 Prompt 构建
3. 双模运行：
   - stdio 模式（兼容 OpenCode、Claude Desktop、Cursor）
   - SSE / streamable-http 模式（用于独立微服务网络化部署）
"""
import argparse
import sys
from typing import Dict, List, Optional, Any

from mcp.server.fastmcp import FastMCP

from service.common.pipeline import (
    update_stage,
    get_stage,
    clear_stage,
    review_relationship_facts
)
from service.bazi.engine import (
    analyze_bazi_interaction,
    bazi_needs_match,
    build_bazi_hehun_prompt,
    build_bazi_partner_choice_prompt
)
from service.ziwei.engine import (
    ziwei_needs_match,
    build_ziwei_hehun_prompt,
    build_ziwei_partner_choice_prompt
)

mcp = FastMCP("Bazi-ziwei-hehun")

# ==============================================================================
# 通用阶段与事实流程工具（Agnostic）
# ==============================================================================

@mcp.tool()
def relationship_stage_update(case_id: str, stage: str, detail: str = "") -> dict:
    """向前端同步推演所处的实时阶段状态（八字与紫微通用）。"""
    return update_stage(case_id, stage, detail)

@mcp.tool()
def relationship_stage_get(case_id: str) -> dict:
    """获取当前推演阶段（八字与紫微通用）。"""
    return get_stage(case_id)

@mcp.tool()
def relationship_stage_clear(case_id: str) -> dict:
    """清理推演阶段状态。"""
    return clear_stage(case_id)

@mcp.tool()
def relationship_fact_review(signals: List[dict], facts: dict) -> dict:
    """审核命理推演标出的关键现实事实疑点，未确认时阻断进入最终分析。"""
    return review_relationship_facts(signals, facts)


# ==============================================================================
# 【八字体系】合婚与择偶专区（与紫微斗数完全隔离）
# ==============================================================================

@mcp.tool()
def bazi_hehun_check_interaction(chart1: dict, chart2: dict) -> dict:
    """【八字专有】计算双方八字命盘的干支刑冲穿绝合做功关系。

    严格聚焦日柱（日支夫妻宫、日干日主）及四柱整体刑冲穿害。
    """
    return analyze_bazi_interaction(chart1, chart2)

@mcp.tool()
def bazi_hehun_needs_match(
    prompt: str,
    api_url: str,
    api_key: str,
    model: str,
    school: str = "blind"
) -> dict:
    """【八字专有】命主核心五行/情感需求与对象八字供给匹配。

    参数 school 可选 "blind"(盲派，默认) 或 "academic"(子平学术派)。
    严禁输出任何紫微斗数术语。
    """
    return bazi_needs_match(prompt, api_url, api_key, model, school=school)

@mcp.tool()
def bazi_hehun_build_prompt(
    question: str,
    my_chart_str: str,
    peer_chart_str: str,
    my_status: str = "",
    peer_status: str = "",
    relationship_status: str = "",
    school: str = "blind",
    facts_ctx: str = "",
    mcp_ctx: str = ""
) -> dict:
    """【八字专有】构建双人八字合婚正式解读 Prompt。"""
    prompt = build_bazi_hehun_prompt(
        question=question,
        my_chart_str=my_chart_str,
        peer_chart_str=peer_chart_str,
        my_status=my_status,
        peer_status=peer_status,
        relationship_status=relationship_status,
        school=school,
        facts_ctx=facts_ctx,
        mcp_ctx=mcp_ctx
    )
    return {"prompt": prompt, "system_role": "bazi_relationship_expert"}

@mcp.tool()
def bazi_partner_choice_build_prompt(
    question: str,
    my_chart_str: str,
    chart_a_str: str,
    chart_b_str: str,
    status_notes: str = "",
    school: str = "blind",
    facts_ctx: str = "",
    mcp_ctx: str = ""
) -> dict:
    """【八字专有】构建八字择偶对比（命主 vs 甲 vs 乙）解读 Prompt。"""
    prompt = build_bazi_partner_choice_prompt(
        question=question,
        my_chart_str=my_chart_str,
        chart_a_str=chart_a_str,
        chart_b_str=chart_b_str,
        status_notes=status_notes,
        school=school,
        facts_ctx=facts_ctx,
        mcp_ctx=mcp_ctx
    )
    return {"prompt": prompt, "system_role": "bazi_partner_choice_expert"}


# ==============================================================================
# 【紫微体系】合婚与择偶专区（与八字四柱完全隔离）
# ==============================================================================

@mcp.tool()
def ziwei_hehun_needs_match(
    prompt: str,
    api_url: str,
    api_key: str,
    model: str
) -> dict:
    """【紫微专有】命主命宫/福德宫星曜需求与对象紫微盘供给匹配。

    严格基于紫微斗数十二宫与星曜四化，严禁输出八字术语。
    """
    return ziwei_needs_match(prompt, api_url, api_key, model)

@mcp.tool()
def ziwei_hehun_build_prompt(
    question: str,
    my_chart_json: str,
    peer_chart_json: str,
    my_status: str = "",
    peer_status: str = "",
    relationship_status: str = "",
    facts_ctx: str = "",
    mcp_ctx: str = ""
) -> dict:
    """【紫微专有】构建双人紫微斗数合婚正式解读 Prompt。"""
    prompt = build_ziwei_hehun_prompt(
        question=question,
        my_chart_json=my_chart_json,
        peer_chart_json=peer_chart_json,
        my_status=my_status,
        peer_status=peer_status,
        relationship_status=relationship_status,
        facts_ctx=facts_ctx,
        mcp_ctx=mcp_ctx
    )
    return {"prompt": prompt, "system_role": "ziwei_relationship_expert"}

@mcp.tool()
def ziwei_partner_choice_build_prompt(
    question: str,
    my_chart_json: str,
    chart_a_json: str,
    chart_b_json: str,
    status_notes: str = "",
    facts_ctx: str = "",
    mcp_ctx: str = ""
) -> dict:
    """【紫微专有】构建紫微斗数择偶对比（命主 vs 甲 vs 乙）解读 Prompt。"""
    prompt = build_ziwei_partner_choice_prompt(
        question=question,
        my_chart_json=my_chart_json,
        chart_a_json=chart_a_json,
        chart_b_json=chart_b_json,
        status_notes=status_notes,
        facts_ctx=facts_ctx,
        mcp_ctx=mcp_ctx
    )
    return {"prompt": prompt, "system_role": "ziwei_partner_choice_expert"}


def main():
    parser = argparse.ArgumentParser(description="Bazi and Ziwei Hehun/Partner Choice MCP Server")
    parser.add_argument("--transport", choices=["stdio", "sse", "streamable-http"], default="stdio",
                        help="Transport protocol (stdio, sse, streamable-http)")
    parser.add_argument("--host", default="127.0.0.1", help="Host to listen on")
    parser.add_argument("--port", type=int, default=18106, help="Port to listen on")
    args = parser.parse_args()

    if args.transport in ["sse", "streamable-http"]:
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.run(transport=args.transport)
    else:
        mcp.run(transport="stdio")

if __name__ == "__main__":
    main()
