"""
子图：endpoint_loop - 遍历接口生成测试用例
包含4路并行生成 + 汇聚合并
"""
from typing import Any
from langgraph.graph import StateGraph
from graphs.state import (
    SubgraphState,
    SubgraphInput,
    SubgraphOutput,
    FuncTestGenInput,
    FuncTestGenOutput,
    BoundaryTestGenInput,
    BoundaryTestGenOutput,
    ExceptionTestGenInput,
    ExceptionTestGenOutput,
    PerfTestGenInput,
    PerfTestGenOutput,
    CaseMergeInput,
    CaseMergeOutput
)
from graphs.nodes.func_test_gen_node import func_test_gen_node
from graphs.nodes.boundary_test_gen_node import boundary_test_gen_node
from graphs.nodes.exception_test_gen_node import exception_test_gen_node
from graphs.nodes.perf_test_gen_node import perf_test_gen_node
from graphs.nodes.case_merge_node import case_merge_node


# ==================== 子图节点包装函数 ====================

def subgraph_entry(state: SubgraphInput) -> dict:
    """子图入口：传递endpoint信息"""
    return {"endpoint": state.endpoint}


def func_test_wrapper(state: SubgraphState) -> dict:
    """功能测试生成包装"""
    from langchain_core.runnables import RunnableConfig
    from langgraph.runtime import Runtime
    from coze_coding_utils.runtime_ctx.context import Context, new_context
    
    ctx = new_context(method="invoke")
    config = RunnableConfig(configurable={"llm_cfg": "config/func_test_llm_cfg.json"})
    runtime = Runtime(context=ctx)
    
    input_state = FuncTestGenInput(endpoint=state.endpoint)
    output = func_test_gen_node(input_state, config, runtime)
    
    return {"func_cases": output.func_cases}


def boundary_test_wrapper(state: SubgraphState) -> dict:
    """边界值测试生成包装"""
    from langchain_core.runnables import RunnableConfig
    from langgraph.runtime import Runtime
    from coze_coding_utils.runtime_ctx.context import Context, new_context
    
    ctx = new_context(method="invoke")
    config = RunnableConfig(configurable={"llm_cfg": "config/boundary_test_llm_cfg.json"})
    runtime = Runtime(context=ctx)
    
    input_state = BoundaryTestGenInput(endpoint=state.endpoint)
    output = boundary_test_gen_node(input_state, config, runtime)
    
    return {"boundary_cases": output.boundary_cases}


def exception_test_wrapper(state: SubgraphState) -> dict:
    """异常场景测试生成包装"""
    from langchain_core.runnables import RunnableConfig
    from langgraph.runtime import Runtime
    from coze_coding_utils.runtime_ctx.context import Context, new_context
    
    ctx = new_context(method="invoke")
    config = RunnableConfig(configurable={"llm_cfg": "config/exception_test_llm_cfg.json"})
    runtime = Runtime(context=ctx)
    
    input_state = ExceptionTestGenInput(endpoint=state.endpoint)
    output = exception_test_gen_node(input_state, config, runtime)
    
    return {"exception_cases": output.exception_cases}


def perf_test_wrapper(state: SubgraphState) -> dict:
    """性能测试生成包装"""
    from langchain_core.runnables import RunnableConfig
    from langgraph.runtime import Runtime
    from coze_coding_utils.runtime_ctx.context import Context, new_context
    
    ctx = new_context(method="invoke")
    config = RunnableConfig(configurable={"llm_cfg": "config/perf_test_llm_cfg.json"})
    runtime = Runtime(context=ctx)
    
    input_state = PerfTestGenInput(endpoint=state.endpoint)
    output = perf_test_gen_node(input_state, config, runtime)
    
    return {"perf_cases": output.perf_cases}


def case_merge_wrapper(state: SubgraphState) -> dict:
    """用例合并包装"""
    from langchain_core.runnables import RunnableConfig
    from langgraph.runtime import Runtime
    from coze_coding_utils.runtime_ctx.context import Context, new_context
    
    ctx = new_context(method="invoke")
    config = RunnableConfig(configurable={"llm_cfg": "config/case_merge_llm_cfg.json"})
    runtime = Runtime(context=ctx)
    
    input_state = CaseMergeInput(
        endpoint=state.endpoint,
        func_cases=state.func_cases,
        boundary_cases=state.boundary_cases,
        exception_cases=state.exception_cases,
        perf_cases=state.perf_cases
    )
    output = case_merge_node(input_state, config, runtime)
    
    return {"merged_cases": output.merged_cases}


def subgraph_exit(state: SubgraphState) -> SubgraphOutput:
    """子图出口：返回合并结果"""
    return SubgraphOutput(merged_cases=state.merged_cases)


# ==================== 构建子图 ====================

builder = StateGraph(
    SubgraphState,
    input_schema=SubgraphInput,
    output_schema=SubgraphOutput
)

# 添加节点
builder.add_node("subgraph_entry", subgraph_entry)
builder.add_node("func_test", func_test_wrapper, metadata={"type": "agent", "llm_cfg": "config/func_test_llm_cfg.json"})
builder.add_node("boundary_test", boundary_test_wrapper, metadata={"type": "agent", "llm_cfg": "config/boundary_test_llm_cfg.json"})
builder.add_node("exception_test", exception_test_wrapper, metadata={"type": "agent", "llm_cfg": "config/exception_test_llm_cfg.json"})
builder.add_node("perf_test", perf_test_wrapper, metadata={"type": "agent", "llm_cfg": "config/perf_test_llm_cfg.json"})
builder.add_node("case_merge", case_merge_wrapper, metadata={"type": "agent", "llm_cfg": "config/case_merge_llm_cfg.json"})
builder.add_node("subgraph_exit", subgraph_exit)

# 设置入口点
builder.set_entry_point("subgraph_entry")

# 4路并行
builder.add_edge("subgraph_entry", "func_test")
builder.add_edge("subgraph_entry", "boundary_test")
builder.add_edge("subgraph_entry", "exception_test")
builder.add_edge("subgraph_entry", "perf_test")

# 汇聚到case_merge
builder.add_edge(["func_test", "boundary_test", "exception_test", "perf_test"], "case_merge")

# 出口
builder.add_edge("case_merge", "subgraph_exit")

# 编译子图
endpoint_subgraph = builder.compile()
