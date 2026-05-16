"""
AI自动化测试用例生成器 - 状态定义
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# ==================== 全局状态 ====================

class GlobalState(BaseModel):
    """全局状态定义"""
    # 输入
    doc_url: str = Field(default="", description="文档URL")
    doc_source: str = Field(default="", description="文档来源URL")
    
    # 文档相关
    raw_doc: str = Field(default="", description="原始文档内容")
    
    # 解析结果
    api_name: str = Field(default="", description="API名称")
    api_version: str = Field(default="", description="API版本")
    endpoints: List[Dict[str, Any]] = Field(default=[], description="接口列表")
    business_flows: List[Dict[str, Any]] = Field(default=[], description="业务流程列表")
    
    # 测试用例
    all_cases: List[Dict[str, Any]] = Field(default=[], description="所有测试用例")
    test_suite: Dict[str, Any] = Field(default={}, description="测试套件")
    
    # 生成结果
    test_code: Dict[str, Any] = Field(default={}, description="生成的测试代码")
    pkg_url: str = Field(default="", description="打包文件URL")
    statistics: Dict[str, Any] = Field(default={}, description="统计信息")
    pkg_contents: List[str] = Field(default=[], description="包内容列表")


# ==================== 图输入输出 ====================

class GraphInput(BaseModel):
    """工作流输入"""
    doc_url: str = Field(..., description="接口文档URL（支持OpenAPI/Swagger/PRD）")


class GraphOutput(BaseModel):
    """工作流输出"""
    api_name: str = Field(..., description="API名称")
    api_version: str = Field(..., description="API版本")
    doc_source: str = Field(..., description="文档来源URL")
    statistics: Dict[str, Any] = Field(..., description="统计信息")
    pkg_url: str = Field(..., description="测试包下载URL")
    pkg_contents: List[str] = Field(default=[], description="包内容列表")


# ==================== 主图节点输入输出 ====================

# ① doc_fetch 节点
class DocFetchInput(BaseModel):
    """文档获取节点输入"""
    doc_url: str = Field(..., description="文档URL")


class DocFetchOutput(BaseModel):
    """文档获取节点输出"""
    raw_doc: str = Field(..., description="原始文档内容")
    doc_source: str = Field(..., description="文档来源URL")


# ② doc_parse 节点
class DocParseInput(BaseModel):
    """文档解析节点输入"""
    raw_doc: str = Field(..., description="原始文档内容")


class DocParseOutput(BaseModel):
    """文档解析节点输出"""
    api_name: str = Field(..., description="API名称")
    api_version: str = Field(..., description="API版本")
    endpoints: List[Dict[str, Any]] = Field(..., description="接口列表")
    business_flows: List[Dict[str, Any]] = Field(..., description="业务流程列表")


# ③ endpoint_loop 节点（调用子图）
class EndpointLoopInput(BaseModel):
    """接口循环节点输入"""
    endpoints: List[Dict[str, Any]] = Field(..., description="接口列表")


class EndpointLoopOutput(BaseModel):
    """接口循环节点输出"""
    all_cases: List[Dict[str, Any]] = Field(..., description="所有测试用例")


# ⑨ review_merge 节点
class ReviewMergeInput(BaseModel):
    """综合合并节点输入"""
    all_cases: List[Dict[str, Any]] = Field(..., description="所有测试用例")
    business_flows: List[Dict[str, Any]] = Field(default=[], description="业务流程列表")


class ReviewMergeOutput(BaseModel):
    """综合合并节点输出"""
    test_suite: Dict[str, Any] = Field(..., description="测试套件")


# ⑩ code_gen 节点
class CodeGenInput(BaseModel):
    """代码生成节点输入"""
    test_suite: Dict[str, Any] = Field(..., description="测试套件")
    api_name: str = Field(..., description="API名称")
    api_version: str = Field(..., description="API版本")


class CodeGenOutput(BaseModel):
    """代码生成节点输出"""
    test_code: Dict[str, Any] = Field(..., description="生成的测试代码")


# ⑪ export_pkg 节点
class ExportPkgInput(BaseModel):
    """导出打包节点输入"""
    test_code: Dict[str, Any] = Field(..., description="测试代码")
    test_suite: Dict[str, Any] = Field(..., description="测试套件")
    api_name: str = Field(..., description="API名称")
    api_version: str = Field(..., description="API版本")


class ExportPkgOutput(BaseModel):
    """导出打包节点输出"""
    pkg_url: str = Field(..., description="打包文件URL")
    statistics: Dict[str, Any] = Field(..., description="统计信息")
    pkg_contents: List[str] = Field(default=[], description="包内容列表")


# ==================== 子图节点输入输出 ====================

# 子图全局状态
class SubgraphState(BaseModel):
    """子图全局状态"""
    endpoint: Dict[str, Any] = Field(default={}, description="当前接口信息")
    func_cases: List[Dict[str, Any]] = Field(default=[], description="功能测试用例")
    boundary_cases: List[Dict[str, Any]] = Field(default=[], description="边界值测试用例")
    exception_cases: List[Dict[str, Any]] = Field(default=[], description="异常场景测试用例")
    perf_cases: List[Dict[str, Any]] = Field(default=[], description="性能测试用例")
    merged_cases: Dict[str, Any] = Field(default={}, description="合并后的用例")


# 子图输入输出
class SubgraphInput(BaseModel):
    """子图输入"""
    endpoint: Dict[str, Any] = Field(..., description="接口信息")


class SubgraphOutput(BaseModel):
    """子图输出"""
    merged_cases: Dict[str, Any] = Field(..., description="合并后的测试用例")


# ④ func_test_gen 节点
class FuncTestGenInput(BaseModel):
    """功能测试生成节点输入"""
    endpoint: Dict[str, Any] = Field(..., description="接口信息")


class FuncTestGenOutput(BaseModel):
    """功能测试生成节点输出"""
    func_cases: List[Dict[str, Any]] = Field(..., description="功能测试用例列表")


# ⑤ boundary_test_gen 节点
class BoundaryTestGenInput(BaseModel):
    """边界值测试生成节点输入"""
    endpoint: Dict[str, Any] = Field(..., description="接口信息")


class BoundaryTestGenOutput(BaseModel):
    """边界值测试生成节点输出"""
    boundary_cases: List[Dict[str, Any]] = Field(..., description="边界值测试用例列表")


# ⑥ exception_test_gen 节点
class ExceptionTestGenInput(BaseModel):
    """异常场景测试生成节点输入"""
    endpoint: Dict[str, Any] = Field(..., description="接口信息")


class ExceptionTestGenOutput(BaseModel):
    """异常场景测试生成节点输出"""
    exception_cases: List[Dict[str, Any]] = Field(..., description="异常场景测试用例列表")


# ⑦ perf_test_gen 节点
class PerfTestGenInput(BaseModel):
    """性能测试生成节点输入"""
    endpoint: Dict[str, Any] = Field(..., description="接口信息")


class PerfTestGenOutput(BaseModel):
    """性能测试生成节点输出"""
    perf_cases: List[Dict[str, Any]] = Field(..., description="性能测试用例列表")


# ⑧ case_merge 节点
class CaseMergeInput(BaseModel):
    """用例合并节点输入"""
    endpoint: Dict[str, Any] = Field(..., description="接口信息")
    func_cases: List[Dict[str, Any]] = Field(default=[], description="功能测试用例")
    boundary_cases: List[Dict[str, Any]] = Field(default=[], description="边界值测试用例")
    exception_cases: List[Dict[str, Any]] = Field(default=[], description="异常场景测试用例")
    perf_cases: List[Dict[str, Any]] = Field(default=[], description="性能测试用例")


class CaseMergeOutput(BaseModel):
    """用例合并节点输出"""
    merged_cases: Dict[str, Any] = Field(..., description="合并后的测试用例")
