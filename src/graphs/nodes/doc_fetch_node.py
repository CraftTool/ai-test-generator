"""
① doc_fetch - 文档获取节点
"""
from typing import Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk.fetch import FetchClient
from graphs.state import DocFetchInput, DocFetchOutput


def doc_fetch_node(
    state: DocFetchInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> DocFetchOutput:
    """
    title: 文档获取
    desc: 拉取接口文档内容，支持OpenAPI/Swagger/PRD等多种格式
    integrations: Fetch URL
    """
    ctx = runtime.context
    
    # 初始化FetchClient
    fetch_client = FetchClient(ctx=ctx)
    
    # 获取文档内容
    response = fetch_client.fetch(url=state.doc_url)
    
    # 提取文本内容
    text_parts = []
    for item in response.content:
        if item.type == "text":
            text_parts.append(item.text)
    
    raw_doc = "\n".join(text_parts)
    
    return DocFetchOutput(raw_doc=raw_doc, doc_source=state.doc_url)
