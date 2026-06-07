# 项目目录结构说明

## 📁 完整目录树

```
Quality control of mammography reports/
│
├── 📄 README.md                          # 项目总览和使用指南
├── 📄 main.py                            # 主入口文件
├── 📄 requirements.txt                   # Python依赖包列表
├── 📄 .env.example                       # 环境变量配置模板
├── 📄 .gitignore                         # Git忽略文件配置
│
├── 📂 prompts/                           # 【Prompt模板目录】
│   └── 📄 quality_check_prompt.yaml     # 乳腺钼靶报告质量审核Prompt
│       ├── name: 模板名称
│       ├── version: 版本号
│       ├── system_role: 系统角色定义
│       ├── user_template: 用户提示词模板
│       ├── parameters: 模型参数配置
│       └── output_schema: 输出格式规范
│
├── 📂 config/                            # 【配置文件目录】
│   ├── 📄 api_config.yaml               # API配置
│   │   ├── api: API提供商信息
│   │   ├── request: 请求配置（超时、重试等）
│   │   └── model_params: 模型参数
│   │
│   └── 📄 evaluation_config.yaml        # 评估配置
│       ├── evaluation: 各评估维度配置
│       │   ├── semantic_similarity: 语义相似度
│       │   ├── birads_matching: BI-RADS匹配
│       │   ├── key_signs_matching: 关键征象匹配
│       │   ├── location_size_matching: 位置大小匹配
│       │   └── terminology_standardization: 术语规范性
│       └── consistency_levels: 一致性等级阈值
│
├── 📂 src/                               # 【源代码目录】
│   ├── 📄 __init__.py                   # 包初始化文件
│   │
│   ├── 📄 prompt_manager.py             # Prompt管理器
│   │   ├── class PromptManager
│   │   │   ├── load_prompt(): 加载Prompt模板
│   │   │   ├── format_prompt(): 格式化Prompt
│   │   │   └── get_parameters(): 获取参数配置
│   │
│   ├── 📄 api_client.py                 # API客户端
│   │   ├── class APIClient
│   │   │   ├── call_api(): 单次API调用（含重试机制）
│   │   │   └── batch_call(): 批量API调用
│   │
│   ├── 📄 report_processor.py           # 报告处理器
│   │   ├── class ReportProcessor
│   │   │   ├── split_report(): 拆分报告为描述和结论
│   │   │   ├── parse_xml_result(): 解析XML格式结果
│   │   │   └── preprocess_excel(): Excel数据预处理
│   │
│   ├── 📄 evaluator.py                  # 评估引擎
│   │   ├── class Evaluator
│   │   │   ├── extract_birads(): 提取BI-RADS分类
│   │   │   ├── compare_birads_flexible(): BI-RADS灵活比较
│   │   │   ├── compare_key_signs(): 关键征象匹配
│   │   │   ├── compare_location_size(): 位置大小匹配
│   │   │   ├── compare_terminology(): 术语规范性比较
│   │   │   └── evaluate_consistency(): 综合一致性评估
│   │
│   └── 📂 utils/                        # 工具函数目录
│       ├── 📄 __init__.py
│       └── 📄 config_loader.py          # 配置加载工具
│           └── load_yaml_config(): 加载YAML配置
│
├── 📂 data/                              # 【数据目录】
│   ├── 📂 raw/                          # 原始数据（只读，不修改）
│   │   └── 📄 乳腺钼靶报告-100份(1).xlsx
│   │
│   ├── 📂 processed/                    # 预处理后的数据
│   │   └── 📄 乳腺钼靶报告-100份(1)-处理后.xlsx
│   │
│   └── 📂 output/                       # 最终输出结果
│       └── 📄 乳腺钼靶报告_审核结果.xlsx
│
├── 📂 scripts/                           # 【脚本目录】
│   ├── 📄 preprocess_data.py            # 数据预处理脚本
│   │   └── main(): 执行Excel列拆分
│   │
│   └── 📄 run_batch_review.py           # 批量审核脚本
│       └── main(): 交互式批量处理
│
├── 📂 tests/                             # 【测试目录】
│   ├── 📄 test_prompt_manager.py        # Prompt管理器测试
│   │   └── class TestPromptManager
│   │       ├── test_load_prompt()
│   │       ├── test_format_prompt()
│   │       └── test_get_parameters()
│   │
│   └── 📄 test_evaluator.py             # 评估引擎测试
│       └── class TestEvaluator
│           ├── test_extract_birads()
│           ├── test_compare_birads_flexible()
│           └── test_evaluate_consistency()
│
├── 📂 docs/                              # 【文档目录】
│   ├── 📄 PROMPT_DESIGN.md              # Prompt设计说明
│   │   ├── 设计理念
│   │   ├── 迭代策略
│   │   ├── 关键设计要点
│   │   └── 优化方向
│   │
│   ├── 📄 EVALUATION_METRICS.md         # 评估指标说明
│   │   ├── 评估框架概述
│   │   ├── 5个评估维度详解
│   │   ├── 一致性等级划分
│   │   └── 自定义评估策略
│   │
│   └── 📄 PROJECT_MIGRATION.md          # 项目改造说明
│       ├── 改造前后对比
│       ├── 核心改进点
│       ├── 迁移指南
│       └── 常见问题
│
├── 📂 logs/                              # 【日志目录】
│   └── 📂 review_logs/                  # 审核日志
│
└── 📂 (旧文件备份)
    ├── 📄 prompt_project.py.backup      # 原始脚本备份
    └── 📄 splitting_excel_columns.py.backup
```

---

## 🔑 核心文件说明

### 1. 配置文件

| 文件 | 用途 | 修改频率 |
|------|------|---------|
| `.env` | API密钥等敏感信息 | 首次设置后很少修改 |
| `config/api_config.yaml` | API端点、模型名称、请求参数 | 切换模型时修改 |
| `config/evaluation_config.yaml` | 评估权重、阈值、词库 | 调优评估策略时修改 |
| `prompts/quality_check_prompt.yaml` | Prompt模板 | **频繁修改**（核心优化对象） |

### 2. 源代码文件

| 文件 | 职责 | 修改场景 |
|------|------|---------|
| `src/prompt_manager.py` | 加载和格式化Prompt | 增加新功能时 |
| `src/api_client.py` | 封装API调用 | 更换API提供商时 |
| `src/report_processor.py` | 报告解析和预处理 | 调整数据格式时 |
| `src/evaluator.py` | 质量评估算法 | 优化评估策略时 |

### 3. 脚本文件

| 文件 | 功能 | 使用方式 |
|------|------|---------|
| `scripts/preprocess_data.py` | 拆分Excel报告列 | `python scripts/preprocess_data.py` |
| `scripts/run_batch_review.py` | 批量审核（交互式） | `python scripts/run_batch_review.py` |

### 4. 主入口

| 文件 | 功能 | 使用场景 |
|------|------|---------|
| `main.py` | 整合所有模块，提供编程接口 | 开发调试或集成到其他系统 |

---

## 🎯 数据流转图

```
原始Excel (data/raw/)
    ↓
[preprocess_data.py] 拆分报告列
    ↓
处理后Excel (data/processed/)
    ↓
[main.py / run_batch_review.py]
    ├→ [prompt_manager.py] 加载Prompt
    ├→ [api_client.py] 调用DeepSeek API
    ├→ [report_processor.py] 解析XML结果
    └→ [evaluator.py] 评估一致性
    ↓
审核结果Excel (data/output/)
```

---

## 📊 模块依赖关系

```
main.py
├── prompt_manager.py
│   └── utils/config_loader.py
├── api_client.py
│   └── utils/config_loader.py
├── report_processor.py
└── evaluator.py
    └── utils/config_loader.py
```

---

## 💡 快速导航

### 想修改Prompt？
👉 编辑 `prompts/quality_check_prompt.yaml`

### 想调整API参数？
👉 编辑 `config/api_config.yaml`

### 想改变评估权重？
👉 编辑 `config/evaluation_config.yaml`

### 想查看评估逻辑？
👉 阅读 `src/evaluator.py`

### 想了解如何使用？
👉 查看 `README.md`

### 想理解Prompt设计？
👉 阅读 `docs/PROMPT_DESIGN.md`

### 想了解评估指标？
👉 阅读 `docs/EVALUATION_METRICS.md`

---

## 🔐 安全提醒

⚠️ **切勿将以下文件提交到公开仓库**：
- `.env`（包含API密钥）
- `data/raw/*.xlsx`（患者隐私数据）
- `data/output/*.xlsx`（审核结果可能包含敏感信息）

已在 `.gitignore` 中配置忽略规则。
