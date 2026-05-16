"""
AI自动化测试用例生成器 - 主图编排
"""
from langgraph.graph import StateGraph, END
from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    DocFetchInput,
    DocFetchOutput,
    DocParseInput,
    DocParseOutput,
    EndpointLoopInput,
    EndpointLoopOutput,
    ReviewMergeInput,
    ReviewMergeOutput,
    CodeGenInput,
    CodeGenOutput,
    ExportPkgInput,
    ExportPkgOutput
)
from graphs.nodes.doc_fetch_node import doc_fetch_node
from graphs.nodes.doc_parse_node import doc_parse_node
from graphs.nodes.endpoint_loop_node import endpoint_loop_node
from graphs.nodes.review_merge_node import review_merge_node
from graphs.nodes.code_gen_node import code_gen_node
from graphs.nodes.export_pkg_node import export_pkg_node


# ==================== 构建主图 ====================

builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)

# 添加节点（直接使用原始节点函数）
builder.add_node("doc_fetch", doc_fetch_node)
builder.add_node("doc_parse", doc_parse_node, metadata={"type": "agent", "llm_cfg": "config/doc_parse_llm_cfg.json"})
builder.add_node("endpoint_loop", endpoint_loop_node, metadata={"type": "looparray"})
builder.add_node("review_merge", review_merge_node, metadata={"type": "agent", "llm_cfg": "config/review_merge_llm_cfg.json"})
builder.add_node("code_gen", code_gen_node, metadata={"type": "agent", "llm_cfg": "config/code_gen_llm_cfg.json"})
builder.add_node("export_pkg", export_pkg_node)

# 设置入口点
builder.set_entry_point("doc_fetch")

# 添加边
builder.add_edge("doc_fetch", "doc_parse")
builder.add_edge("doc_parse", "endpoint_loop")
builder.add_edge("endpoint_loop", "review_merge")
builder.add_edge("review_merge", "code_gen")
builder.add_edge("code_gen", "export_pkg")
builder.add_edge("export_pkg", END)

# 编译主图
main_graph = builder.compile()
