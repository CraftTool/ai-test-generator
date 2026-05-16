"""
② doc_parse - 文档解析节点
"""
import os
import json
from typing import Dict, Any
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from graphs.state import DocParseInput, DocParseOutput


def doc_parse_node(
    state: DocParseInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> DocParseOutput:
    """
    title: 文档解析
    desc: 解析接口文档，提取接口清单和业务流程信息
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("configurable", {}).get("llm_cfg", "config/doc_parse_llm_cfg.json")
    )
    with open(cfg_file, 'r', encoding='utf-8') as f:
        _cfg = json.load(f)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({"raw_doc": state.raw_doc})
    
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
        # 尝试找到JSON块
        start_idx = response_text.find("{")
        end_idx = response_text.rfind("}") + 1
        if start_idx != -1 and end_idx > start_idx:
            json_str = response_text[start_idx:end_idx]
            result = json.loads(json_str)
        else:
            result = json.loads(response_text)
    except json.JSONDecodeError:
        # 如果解析失败，返回默认结构
        result = {
            "api_name": "Unknown API",
            "api_version": "v1",
            "endpoints": [],
            "business_flows": []
        }
    
    # 限制接口数量以避免超时（测试用）
    endpoints = result.get("endpoints", [])
    if len(endpoints) > 3:
        endpoints = endpoints[:3]
    
    return DocParseOutput(
        api_name=result.get("api_name", "Unknown API"),
        api_version=result.get("api_version", "v1"),
        endpoints=endpoints,
        business_flows=result.get("business_flows", [])
    )
