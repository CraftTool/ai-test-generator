# AI 自动化测试用例生成器

从接口文档（OpenAPI/Swagger/PRD）自动生成完整的 pytest 测试代码，支持功能测试、边界值测试、异常场景测试、性能测试。

## 🎯 核心功能

- **功能测试（Happy Path）**：验证正常流程和预期结果
- **边界值测试**：最小值、最大值、超限等边界场景
- **异常场景测试**：参数错误、格式错误、业务冲突等
- **性能测试**：响应时间、并发、持续负载等场景

## 📊 工作流架构

```
接口文档URL (OpenAPI/Swagger/PRD)
         │
         ▼
    ┌─────────────────┐
    │  ① 拉取文档     │
    └────────┬────────┘
             │
             ▼
    ┌─────────────────┐
    │  ② LLM解析接口  │
    └────────┬────────┘
             │
             ▼
    ┌─────────────────────────┐
    │  ③ 循环遍历接口         │
    │                         │
    │  ┌─ 功能测试生成 ─┐    │
    │  ├─ 边界值测试 ──┤    │ ← 4路并行
    │  ├─ 异常场景 ────┤    │
    │  └─ 性能测试 ────┘    │
    │         │              │
    │         ▼              │
    │    合并去重             │
    └────────┬────────────────┘
             │
             ▼
    ┌─────────────────┐
    │  ④ 全局编排      │
    └────────┬────────┘
             │
             ▼
    ┌─────────────────┐
    │  ⑤ 生成pytest   │
    └────────┬────────┘
             │
             ▼
    ┌─────────────────┐
    │  ⑥ 打包输出      │
    └─────────────────┘
             │
             ▼
    测试包下载链接
```

## 🚀 快速开始

### 方式一：HTTP 服务调用

```bash
# 启动HTTP服务
bash scripts/http_run.sh -m http -p 5000

# 调用接口
curl -X POST http://localhost:5000/run \
  -H "Content-Type: application/json" \
  -d '{"doc_url": "https://petstore.swagger.io/v2/swagger.json"}'
```

### 方式二：本地直接运行

```bash
# 运行完整工作流
bash scripts/local_run.sh -m flow

# 或运行单个节点（调试用）
bash scripts/local_run.sh -m node -n doc_parse
```

## 📥 输入格式

支持以下文档类型：

- **OpenAPI/Swagger JSON/YAML**：标准的API规范文档
- **PRD文档**：产品需求文档（Markdown/HTML）
- **API文档网页**：可直接抓取的在线文档

```json
{
  "doc_url": "https://petstore.swagger.io/v2/swagger.json"
}
```

## 📤 输出格式

工作流返回完整的测试包，包含：

```json
{
  "api_name": "Swagger Petstore",
  "api_version": "1.0.6",
  "doc_source": "https://petstore.swagger.io/v2/swagger.json",
  "statistics": {
    "endpoints": 6,
    "business_flows": 1,
    "total_test_cases": 59,
    "by_type": {
      "functional": 15,
      "boundary": 20,
      "exception": 18,
      "performance": 6
    },
    "by_priority": {
      "P0": 8,
      "P1": 10,
      "P2": 41
    },
    "estimated_coverage": "95%"
  },
  "pkg_url": "https://xxx.test_pkg.zip",
  "pkg_contents": [
    "test_pet_upload_image.py",
    "test_pet_creation.py",
    "test_pet_update.py",
    "test_pet_lifecycle.py",
    "conftest.py",
    "requirements.txt",
    "README.md"
  ]
}
```

## 📦 测试包内容

生成的测试包包含：

| 文件 | 说明 |
|------|------|
| `test_*.py` | pytest测试文件（每个接口/流程一个） |
| `conftest.py` | pytest配置和fixtures |
| `requirements.txt` | Python依赖（pytest, requests等） |
| `README.md` | 测试运行说明 |

## 🧪 测试用例示例

生成的测试代码示例：

```python
class TestCreateUser:
    """POST /api/v1/users - 创建用户"""

    @pytest.mark.p0
    @pytest.mark.functional
    def test_create_user_success(self, clean_db):
        """TC-FUNC-001: 创建用户-正常参数"""
        payload = {"name": "张三", "age": 25, "email": "zhangsan@example.com"}
        resp = requests.post(f"{BASE_URL}/users", json=payload)
        
        assert resp.status_code == 201
        assert resp.json()["id"] is not None
        assert resp.json()["name"] == "张三"

    @pytest.mark.boundary
    @pytest.mark.parametrize("name,expected", [
        ("AB", 201),           # min
        ("A" * 50, 201),       # max
        ("A" * 51, 400),       # max+
    ])
    def test_name_boundary(self, name, expected, clean_db):
        """TC-BND-001~003: name 边界值"""
        payload = {"name": name, "age": 18, "email": "test@test.com"}
        resp = requests.post(f"{BASE_URL}/users", json=payload)
        assert resp.status_code == expected
```

## 📊 测试覆盖维度

### 1. 功能测试（Functional）
- 正常参数验证
- 最小合法参数
- 完整业务流程

### 2. 边界值测试（Boundary）
- 字符串长度：最小值、最大值、超限
- 数值范围：最小值、最大值、负数
- 数组长度：空数组、单元素、超限

### 3. 异常场景测试（Exception）
- 必填字段缺失
- 字段格式错误（email、URL等）
- 业务冲突（重复创建、资源不存在）
- 协议层错误（Content-Type错误、JSON格式错误）

### 4. 性能测试（Performance）
- 单用户响应时间
- 并发用户测试
- 持续负载测试

## ⚙️ 配置说明

LLM配置文件位于 `config/` 目录：

| 配置文件 | 模型 | 温度 | 用途 |
|---------|------|------|------|
| `doc_parse_llm_cfg.json` | doubao-seed-pro | 0.1 | 文档解析（精准度关键） |
| `func_test_llm_cfg.json` | doubao-seed-pro | 0.2 | 功能测试生成 |
| `boundary_test_llm_cfg.json` | doubao-seed-pro | 0.2 | 边界值测试（需严谨） |
| `exception_test_llm_cfg.json` | doubao-seed-pro | 0.3 | 异常场景（需想象力） |
| `perf_test_llm_cfg.json` | doubao-seed-lite | 0.2 | 性能测试场景 |
| `code_gen_llm_cfg.json` | doubao-seed-pro | 0.1 | 代码生成（语法正确性关键） |

## 🎨 特性亮点

- ✅ **4路并行生成**：功能/边界/异常/性能同时生成
- ✅ **全局去重**：智能识别重复用例
- ✅ **业务流编排**：自动生成端到端测试
- ✅ **优先级分类**：P0/P1/P2三级优先级
- ✅ **完整pytest代码**：可直接运行，无需修改
- ✅ **对象存储输出**：自动打包上传，提供下载链接

## 📈 性能指标

| 文档规模 | 接口数 | 生成用例数 | 执行时间 |
|---------|--------|-----------|---------|
| 小型API | 5-10 | 50-100 | 30-60秒 |
| 中型API | 10-20 | 100-200 | 60-120秒 |
| 大型API | 20+ | 200+ | 120-300秒 |

## 🔧 开发说明

### 项目结构

```
src/graphs/
├── state.py              # 状态定义
├── graph.py              # 主图编排
├── loop_graph.py         # 子图（接口循环）
└── nodes/                # 所有节点
    ├── doc_fetch_node.py
    ├── doc_parse_node.py
    ├── endpoint_loop_node.py
    ├── review_merge_node.py
    ├── code_gen_node.py
    ├── export_pkg_node.py
    ├── func_test_gen_node.py
    ├── boundary_test_gen_node.py
    ├── exception_test_gen_node.py
    ├── perf_test_gen_node.py
    └── case_merge_node.py
```

### 节点类型

- **task**：普通任务节点（文档获取、打包等）
- **agent**：LLM节点（解析、生成、合并等）
- **looparray**：循环节点（遍历接口列表）

## 📝 注意事项

1. **文档格式**：建议使用标准的OpenAPI/Swagger格式，解析效果最佳
2. **接口数量**：单个文档建议不超过30个接口，避免超时
3. **执行环境**：需要网络访问（拉取文档）和对象存储（上传测试包）
4. **LLM调用**：每个接口约5次LLM调用，注意成本控制

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License
