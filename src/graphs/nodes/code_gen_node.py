"""
⑩ code_gen - 代码生成节点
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
from graphs.state import CodeGenInput, CodeGenOutput


def code_gen_node(
    state: CodeGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> CodeGenOutput:
    """
    title: 代码生成
    desc: 生成可执行的pytest测试代码
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("configurable", {}).get("llm_cfg", "config/code_gen_llm_cfg.json")
    )
    with open(cfg_file, 'r', encoding='utf-8') as f:
        _cfg = json.load(f)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "test_suite": json.dumps(state.test_suite, ensure_ascii=False, indent=2),
        "api_name": state.api_name,
        "api_version": state.api_version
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
            test_code = json.loads(json_str)
        else:
            test_code = json.loads(response_text)
    except json.JSONDecodeError:
        test_code = {
            "test_user_api.py": "# 测试代码生成失败",
            "conftest.py": "# Fixtures生成失败"
        }
    
    return CodeGenOutput(test_code=test_code)
