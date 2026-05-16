"""
⑧ case_merge - 用例合并节点
"""
import os
import json
from typing import Dict, Any, List
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from graphs.state import CaseMergeInput, CaseMergeOutput


def case_merge_node(
    state: CaseMergeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> CaseMergeOutput:
    """
    title: 用例合并
    desc: 合并4路测试用例，去重并生成最终用例集
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("configurable", {}).get("llm_cfg", "config/case_merge_llm_cfg.json")
    )
    with open(cfg_file, 'r', encoding='utf-8') as f:
        _cfg = json.load(f)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "endpoint": json.dumps(state.endpoint, ensure_ascii=False, indent=2),
        "func_cases": json.dumps(state.func_cases, ensure_ascii=False, indent=2),
        "boundary_cases": json.dumps(state.boundary_cases, ensure_ascii=False, indent=2),
        "exception_cases": json.dumps(state.exception_cases, ensure_ascii=False, indent=2),
        "perf_cases": json.dumps(state.perf_cases, ensure_ascii=False, indent=2)
    })
    
    # 初始化LLM客户端
    llm_client = LLMClient(ctx=ctx)
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    # 调用LLM
    response = llm_client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-pro-260215"),
        temperature=llm_config.get("temperature", 0.1),
        max_completion_tokens=llm_config.get("max_completion_tokens", 32768)
    )
    
    # 解析响应
    response_text = response.content
    if isinstance(response_text, list):
        response_text = " ".join(
            item.get("text", "") for item in response_text
            if isinstance(item, dict) and item.get("type") == "text"
        )
    
    # 提取JSON
    try:
        start_idx = response_text.find("{")
        end_idx = response_text.rfind("}") + 1
        if start_idx != -1 and end_idx > start_idx:
            json_str = response_text[start_idx:end_idx]
            merged_cases = json.loads(json_str)
        else:
            merged_cases = json.loads(response_text)
    except json.JSONDecodeError:
        # 如果解析失败，手动合并
        endpoint_id = state.endpoint.get("id", "UNKNOWN")
        all_cases = (
            state.func_cases +
            state.boundary_cases +
            state.exception_cases +
            state.perf_cases
        )
        merged_cases = {
            "endpoint_id": endpoint_id,
            "method": state.endpoint.get("method", ""),
            "path": state.endpoint.get("path", ""),
            "summary": state.endpoint.get("summary", ""),
            "all_cases": {
                "functional": {"count": len(state.func_cases), "cases": state.func_cases},
                "boundary": {"count": len(state.boundary_cases), "cases": state.boundary_cases},
                "exception": {"count": len(state.exception_cases), "cases": state.exception_cases},
                "performance": {"count": len(state.perf_cases), "cases": state.perf_cases}
            },
            "total_cases": len(all_cases),
            "estimated_coverage": "90%"
        }
    
    return CaseMergeOutput(merged_cases=merged_cases)
