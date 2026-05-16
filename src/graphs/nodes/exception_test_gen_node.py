"""
⑥ exception_test_gen - 异常场景测试用例生成节点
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
from graphs.state import ExceptionTestGenInput, ExceptionTestGenOutput


def exception_test_gen_node(
    state: ExceptionTestGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ExceptionTestGenOutput:
    """
    title: 异常场景测试生成
    desc: 为接口生成异常场景测试用例（参数错误、格式错误、冲突等）
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("configurable", {}).get("llm_cfg", "config/exception_test_llm_cfg.json")
    )
    with open(cfg_file, 'r', encoding='utf-8') as f:
        _cfg = json.load(f)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "endpoint": json.dumps(state.endpoint, ensure_ascii=False, indent=2)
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
        temperature=llm_config.get("temperature", 0.3),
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
            result = json.loads(json_str)
        else:
            result = json.loads(response_text)
        
        exception_cases = result.get("cases", [])
    except json.JSONDecodeError:
        exception_cases = []
    
    return ExceptionTestGenOutput(exception_cases=exception_cases)
