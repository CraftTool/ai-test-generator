"""
③ endpoint_loop - 接口循环节点（调用子图）
"""
from typing import Dict, Any, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import EndpointLoopInput, EndpointLoopOutput
from graphs.loop_graph import endpoint_subgraph


def endpoint_loop_node(
    state: EndpointLoopInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> EndpointLoopOutput:
    """
    title: 接口用例生成循环
    desc: 遍历每个接口，调用子图生成各类测试用例
    """
    ctx = runtime.context
    
    all_cases = []
    
    # 遍历每个接口
    for endpoint in state.endpoints:
        # 调用子图处理单个接口
        subgraph_input = {"endpoint": endpoint}
        result = endpoint_subgraph.invoke(subgraph_input)
        
        # 收集结果
        merged_cases = result.get("merged_cases", {})
        if merged_cases:
            all_cases.append(merged_cases)
    
    return EndpointLoopOutput(all_cases=all_cases)
