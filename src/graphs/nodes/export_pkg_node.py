"""
⑪ export_pkg - 导出打包节点
"""
import os
import json
import tempfile
import zipfile
from typing import Dict, Any, List
from datetime import datetime
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk.s3 import S3SyncStorage
from coze_coding_dev_sdk import DocumentGenerationClient
from graphs.state import ExportPkgInput, ExportPkgOutput


def export_pkg_node(
    state: ExportPkgInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ExportPkgOutput:
    """
    title: 导出打包
    desc: 打包测试代码、用例清单和报告模板，上传到对象存储
    integrations: 对象存储, 文档生成
    """
    ctx = runtime.context
    
    # 初始化对象存储客户端
    storage = S3SyncStorage(
        endpoint_url=os.getenv("COZE_BUCKET_ENDPOINT_URL"),
        access_key="",
        secret_key="",
        bucket_name=os.getenv("COZE_BUCKET_NAME"),
        region="cn-beijing"
    )
    
    # 初始化文档生成客户端
    doc_client = DocumentGenerationClient()
    
    # 准备统计信息
    test_suite = state.test_suite
    unit_tests = test_suite.get("unit_tests", [])
    integration_tests = test_suite.get("integration_tests", [])
    e2e_tests = test_suite.get("e2e_tests", [])
    
    total_cases = len(unit_tests) + len(integration_tests) + len(e2e_tests)
    
    # 统计各类型用例数量
    by_type: Dict[str, int] = {}
    by_priority: Dict[str, int] = {}
    
    for test in unit_tests + integration_tests + e2e_tests:
        test_type = test.get("type", "unknown")
        by_type[test_type] = by_type.get(test_type, 0) + 1
        
        priority = test.get("priority", "P2")
        by_priority[priority] = by_priority.get(priority, 0) + 1
    
    statistics = {
        "endpoints": len(state.test_code.keys()),
        "business_flows": len(test_suite.get("business_flows", [])),
        "total_test_cases": total_cases,
        "by_type": by_type,
        "by_priority": by_priority,
        "estimated_coverage": f"{min(95, total_cases * 3)}%"
    }
    
    # 生成用例清单CSV
    csv_data = [["用例ID", "接口", "方法", "类型", "标题", "优先级", "输入", "期望状态"]]
    for test in unit_tests + integration_tests + e2e_tests:
        csv_data.append([
            test.get("id", ""),
            test.get("endpoint", ""),
            test.get("method", ""),
            test.get("type", ""),
            test.get("title", ""),
            test.get("priority", ""),
            json.dumps(test.get("input", {}), ensure_ascii=False),
            str(test.get("expected_status", ""))
        ])
    
    csv_url = doc_client.create_xlsx_from_2d_list(
        data=csv_data,
        title=f"test_cases_{state.api_name}_{state.api_version}",
        sheet_name="用例清单"
    )
    
    # 创建临时目录打包文件
    pkg_contents = []
    with tempfile.TemporaryDirectory() as tmpdir:
        # 写入测试代码文件
        for filename, code in state.test_code.items():
            filepath = os.path.join(tmpdir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code)
            pkg_contents.append(filename)
        
        # 生成README.md
        readme_content = f"""# {state.api_name} 测试套件

## 基本信息
- **API名称**: {state.api_name}
- **API版本**: {state.api_version}
- **生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 统计信息
- **总用例数**: {total_cases}
- **单元测试**: {len(unit_tests)}
- **集成测试**: {len(integration_tests)}
- **端到端测试**: {len(e2e_tests)}

## 运行方式
```bash
# 安装依赖
pip install -r requirements.txt

# 运行所有测试
pytest

# 运行特定类型测试
pytest -m functional
pytest -m boundary
pytest -m exception
pytest -m performance
```
"""
        readme_path = os.path.join(tmpdir, "README.md")
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        pkg_contents.append("README.md")
        
        # 生成requirements.txt
        requirements = """pytest>=7.0.0
requests>=2.28.0
pytest-html>=3.1.0
"""
        req_path = os.path.join(tmpdir, "requirements.txt")
        with open(req_path, 'w', encoding='utf-8') as f:
            f.write(requirements)
        pkg_contents.append("requirements.txt")
        
        # 打包为ZIP
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        zip_filename = f"test_pkg_{state.api_name}_{state.api_version}_{timestamp}.zip"
        zip_path = os.path.join(tmpdir, zip_filename)
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for filename in os.listdir(tmpdir):
                if filename != zip_filename:
                    filepath = os.path.join(tmpdir, filename)
                    zipf.write(filepath, filename)
        
        # 上传到对象存储
        with open(zip_path, 'rb') as f:
            zip_content = f.read()
        
        file_key = storage.upload_file(
            file_content=zip_content,
            file_name=zip_filename,
            content_type="application/zip"
        )
        
        # 生成下载URL
        pkg_url = storage.generate_presigned_url(
            key=file_key,
            expire_time=86400 * 7  # 7天有效期
        )
    
    return ExportPkgOutput(
        pkg_url=pkg_url,
        statistics=statistics,
        pkg_contents=pkg_contents
    )
