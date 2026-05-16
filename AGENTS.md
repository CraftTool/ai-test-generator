## 项目概述
- **名称**: AI自动化测试用例生成器
- **功能**: 从接口文档自动生成完整的pytest测试代码，支持功能测试、边界值测试、异常场景测试、性能测试

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| doc_fetch | `nodes/doc_fetch_node.py` | task | 拉取接口文档内容 | - | - |
| doc_parse | `nodes/doc_parse_node.py` | agent | 解析文档提取接口清单和业务流程 | - | `config/doc_parse_llm_cfg.json` |
| endpoint_loop | `nodes/endpoint_loop_node.py` | looparray | 遍历接口生成测试用例（调用子图） | - | - |
| review_merge | `nodes/review_merge_node.py` | agent | 综合合并所有用例，全局去重编排 | - | `config/review_merge_llm_cfg.json` |
| code_gen | `nodes/code_gen_node.py` | agent | 生成可执行的pytest代码 | - | `config/code_gen_llm_cfg.json` |
| export_pkg | `nodes/export_pkg_node.py` | task | 打包测试代码并上传对象存储 | - | - |
| func_test_gen | `nodes/func_test_gen_node.py` | agent | 生成功能测试用例（Happy Path） | - | `config/func_test_llm_cfg.json` |
| boundary_test_gen | `nodes/boundary_test_gen_node.py` | agent | 生成边界值测试用例 | - | `config/boundary_test_llm_cfg.json` |
| exception_test_gen | `nodes/exception_test_gen_node.py` | agent | 生成异常场景测试用例 | - | `config/exception_test_llm_cfg.json` |
| perf_test_gen | `nodes/perf_test_gen_node.py` | agent | 生成性能测试场景 | - | `config/perf_test_llm_cfg.json` |
| case_merge | `nodes/case_merge_node.py` | agent | 合并去重单个接口的所有测试用例 | - | `config/case_merge_llm_cfg.json` |

**类型说明**: task(普通任务) / agent(大模型节点) / looparray(列表循环，调用子图)

## 子图清单
| 子图名 | 文件位置 | 功能描述 | 被调用节点 |
|-------|---------|------|---------|
| endpoint_subgraph | `graphs/loop_graph.py` | 4路并行生成测试用例（功能/边界/异常/性能）+ 合并去重 | endpoint_loop |

## 技能使用
- **doc_fetch**: 使用 Fetch URL 技能拉取文档内容
- **doc_parse**: 使用 LLM 技能（doubao-seed-2-0-pro-260215）解析文档
- **func_test_gen**: 使用 LLM 技能生成功能测试用例
- **boundary_test_gen**: 使用 LLM 技能生成边界值测试用例
- **exception_test_gen**: 使用 LLM 技能生成异常场景测试用例
- **perf_test_gen**: 使用 LLM 技能生成性能测试场景
- **case_merge**: 使用 LLM 技能合并去重测试用例
- **review_merge**: 使用 LLM 技能综合合并所有接口的用例
- **code_gen**: 使用 LLM 技能生成pytest代码
- **export_pkg**: 使用 Document Generation 技能生成测试包，使用 Storage 技能上传对象存储

## 工作流程
```
输入: 接口文档URL (OpenAPI/Swagger/PRD)
  │
  ▼
doc_fetch → 拉取文档内容
  │
  ▼
doc_parse → 解析出接口清单和业务流程
  │
  ▼
endpoint_loop [子图循环遍历接口]
  │
  ├─ func_test_gen (功能测试)
  ├─ boundary_test_gen (边界值测试)  ← 4路并行
  ├─ exception_test_gen (异常场景)
  └─ perf_test_gen (性能测试)
       │
       ▼
    case_merge → 合并去重
  │
  ▼
review_merge → 全局去重编排业务流测试
  │
  ▼
code_gen → 生成pytest代码
  │
  ▼
export_pkg → 打包上传对象存储
  │
  ▼
输出: { pkg_url, statistics, ... }
```

## 输出格式
工作流输出包含：
- **pkg_url**: 测试包下载链接（包含pytest代码、conftest.py、requirements.txt等）
- **statistics**: 统计信息（接口数、用例数、覆盖率等）
- **pkg_contents**: 测试包内容清单
