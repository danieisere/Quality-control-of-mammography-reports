# 🎯 乳腺钼靶报告质控系统 - 架构总览

## 📐 系统架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                     用户界面层 (User Interface)                   │
├─────────────────────────────────────────────────────────────────┤
│  scripts/run_batch_review.py  │  main.py  │  (未来: Web UI)     │
└──────────────┬──────────────────┴───────────┴──────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────────────┐
│                   业务逻辑层 (Business Logic)                     │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ Prompt管理器      │  │ API客户端     │  │ 报告处理器        │  │
│  │                  │  │              │  │                  │  │
│  │ • 加载YAML模板   │  │ • API调用    │  │ • 拆分报告       │  │
│  │ • 格式化变量     │  │ • 重试机制   │  │ • XML解析       │  │
│  │ • 参数管理       │  │ • 限流控制   │  │ • 数据预处理     │  │
│  └────────┬─────────┘  └──────┬───────┘  └────────┬─────────┘  │
│           │                   │                    │             │
│           └───────────────────┼────────────────────┘             │
│                               │                                  │
│                    ┌──────────▼──────────┐                       │
│                    │   评估引擎           │                       │
│                    │                    │                       │
│                    │ • 语义相似度(20分)  │                       │
│                    │ • BI-RADS匹配(30分) │                       │
│                    │ • 征象匹配(25分)    │                       │
│                    │ • 位置大小(15分)    │                       │
│                    │ • 术语规范(10分)    │                       │
│                    └────────────────────┘                       │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                   配置管理层 (Configuration)                      │
├─────────────────────────────────────────────────────────────────┤
│  prompts/quality_check_prompt.yaml  # Prompt模板                │
│  config/api_config.yaml               # API配置                 │
│  config/evaluation_config.yaml        # 评估配置                │
│  .env                                 # 环境变量(API密钥)       │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                   数据持久层 (Data Layer)                         │
├─────────────────────────────────────────────────────────────────┤
│  data/raw/          # 原始Excel文件                             │
│  data/processed/    # 预处理后的Excel                           │
│  data/output/       # 审核结果Excel                             │
│  logs/review_logs/  # 运行日志                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 数据处理流程

```
┌──────────────┐
│ 原始Excel文件 │  (包含: 患者ID, 初级医生报告, 审核医师描述/结论)
└──────┬───────┘
       │
       ▼
┌─────────────────────┐
│ preprocess_data.py  │  拆分"初级医生报告"为两列:
│                     │  - 初级医生检查描述
└──────┬──────────────┘  - 初级医生诊断结论
       │
       ▼
┌──────────────────┐
│ 处理后Excel文件   │  (6列标准化数据)
└──────┬───────────┘
       │
       ▼
┌──────────────────────────────────────────┐
│      run_batch_review.py / main.py       │
│                                          │
│  for each report in Excel:              │
│    ├─→ [Prompt Manager] 加载并格式化Prompt│
│    ├─→ [API Client] 调用DeepSeek API     │
│    ├─→ [Report Processor] 解析XML结果    │
│    └─→ [Evaluator] 评估一致性            │
└──────┬───────────────────────────────────┘
       │
       ▼
┌──────────────────┐
│ 审核结果Excel文件 │  (新增6列: AI审核结果+一致性评估)
└──────────────────┘
```

---

## 🧩 模块交互图

```
┌─────────────┐
│   main.py   │  ← 主入口，协调所有模块
└──────┬──────┘
       │
       ├──────────────┬──────────────┬──────────────┐
       ▼              ▼              ▼              ▼
┌────────────┐ ┌────────────┐ ┌────────────┐ ┌──────────┐
│  Prompt    │ │    API     │ │  Report    │ │Evaluator │
│  Manager   │ │  Client    │ │ Processor  │ │          │
└──────┬─────┘ └──────┬─────┘ └──────┬─────┘ └────┬─────┘
       │              │              │             │
       ▼              ▼              ▼             ▼
  ┌─────────┐   ┌──────────┐  ┌──────────┐  ┌──────────┐
  │ YAML文件 │   │DeepSeek  │  │ Excel文件 │  │Sentence  │
  │         │   │  API     │  │          │  │Transformer│
  └─────────┘   └──────────┘  └──────────┘  └──────────┘
```

---

## 📊 核心类关系图

```
┌─────────────────────────────────────────────────┐
│           MammographyQCSystem (main.py)          │
│                                                  │
│  Attributes:                                     │
│  ├─ prompt_manager: PromptManager                │
│  ├─ api_client: APIClient                        │
│  ├─ report_processor: ReportProcessor            │
│  └─ evaluator: Evaluator                         │
│                                                  │
│  Methods:                                        │
│  ├─ process_single_report()                      │
│  └─ batch_process()                              │
└─────────────────────────────────────────────────┘
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
┌──────────────┐ ┌──────────┐ ┌──────────┐
│ PromptManager│ │APIClient │ │Evaluator │
│              │ │          │ │          │
│ +load_prompt │ │+call_api │ │+evaluate_│
│ +format_     │ │+batch_   │ │ consist- │
│  prompt      │ │ call     │ │ ency     │
│ +get_params  │ │          │ │          │
└──────────────┘ └──────────┘ └──────────┘
        │
        ▼
┌──────────────────┐
│ ReportProcessor  │
│                  │
│ +split_report    │
│ +parse_xml_result│
│ +preprocess_excel│
└──────────────────┘
```

---

## 🎨 配置文件层次结构

```
项目配置体系
│
├─ 环境变量 (.env)
│   ├─ DEEPSEEK_API_KEY
│   ├─ DEEPSEEK_BASE_URL
│   └─ MODEL_NAME
│
├─ API配置 (config/api_config.yaml)
│   ├─ api.provider
│   ├─ api.base_url
│   ├─ api.model_name
│   ├─ request.timeout
│   ├─ request.max_retries
│   └─ model_params.*
│
├─ 评估配置 (config/evaluation_config.yaml)
│   ├─ evaluation.semantic_similarity
│   ├─ evaluation.birads_matching
│   ├─ evaluation.key_signs_matching
│   ├─ evaluation.location_size_matching
│   ├─ evaluation.terminology_standardization
│   └─ consistency_levels.*
│
└─ Prompt模板 (prompts/quality_check_prompt.yaml)
    ├─ name
    ├─ version
    ├─ system_role
    ├─ user_template
    ├─ parameters.*
    └─ output_schema
```

---

## 🔑 关键设计模式

### 1. **策略模式 (Strategy Pattern)**
```python
# 不同的评估维度作为独立策略
evaluator.compare_birads_flexible()
evaluator.compare_key_signs()
evaluator.compare_location_size()
```

### 2. **工厂模式 (Factory Pattern)**
```python
# PromptManager根据名称加载不同模板
prompt_manager.load_prompt('quality_check_prompt')
prompt_manager.load_prompt('quality_check_prompt_v2')
```

### 3. **单例模式 (Singleton Pattern)**
```python
# 配置只加载一次，全局共享
config = load_yaml_config('config/api_config.yaml')
```

### 4. **模板方法模式 (Template Method)**
```python
# 批量处理框架固定，具体步骤可定制
batch_process(df):
    for each report:
        → format_prompt()    # 可替换
        → call_api()         # 可替换
        → parse_result()     # 可替换
        → evaluate()         # 可替换
```

---

## 📈 性能优化点

### 1. **API调用优化**
- ✅ 重试机制（最多3次）
- ✅ 限流控制（请求间隔1秒）
- ✅ 超时设置（30秒）

### 2. **模型加载优化**
- ✅ SentenceTransformer模型只加载一次
- ✅ Prompt模板缓存（避免重复读取文件）

### 3. **数据处理优化**
- ✅ 使用pandas向量化操作
- ✅ 分批处理大文件

### 4. **内存优化**
- ✅ 逐条处理报告，避免一次性加载全部结果
- ✅ 及时释放不再使用的对象

---

## 🛡️ 安全设计

### 1. **敏感信息管理**
```
✅ API密钥存储在.env文件
✅ .env已加入.gitignore
✅ 通过os.getenv()读取
```

### 2. **输入验证**
```python
# 检查空值
if pd.isna(description) and pd.isna(conclusion):
    continue

# 检查文件存在性
if not os.path.exists(prompt_path):
    raise FileNotFoundError(...)
```

### 3. **错误处理**
```python
try:
    response = client.chat.completions.create(...)
except Exception as e:
    logger.error(f"API调用失败: {e}")
    return None
```

### 4. **数据隐私**
```
✅ 原始数据与输出数据分离
✅ 建议对数据进行脱敏处理
✅ 不将患者数据提交到版本控制
```

---

## 🚀 扩展性设计

### 1. **支持新模型**
只需修改 `config/api_config.yaml`：
```yaml
api:
  provider: "openai"  # 从deepseek改为openai
  base_url: "https://api.openai.com/v1"
  model_name: "gpt-4"
```

### 2. **支持新Prompt**
创建新的YAML文件即可：
```
prompts/quality_check_prompt_v2.yaml
prompts/quality_check_prompt_v3.yaml
```

### 3. **支持新评估维度**
在 `Evaluator` 类中添加新方法：
```python
def evaluate_new_dimension(self, model_text, gt_text):
    # 实现新的评估逻辑
    return score
```

### 4. **支持新数据源**
实现新的数据加载器：
```python
class DatabaseLoader:
    def load_reports(self):
        # 从数据库读取
        pass
```

---

## 📝 代码规范

### 1. **命名规范**
- 类名：PascalCase (`PromptManager`, `APIClient`)
- 函数名：snake_case (`load_prompt`, `call_api`)
- 常量：UPPER_CASE (`MAX_RETRIES`)

### 2. **文档规范**
- 每个模块有docstring
- 每个函数有参数和返回值说明
- 复杂逻辑有注释

### 3. **异常处理**
- 使用具体的异常类型
- 记录详细的错误日志
- 提供友好的错误提示

### 4. **类型提示**
```python
def extract_birads(text: str) -> str:
    ...

def evaluate_consistency(
    model_text: str, 
    gt_text: str
) -> Tuple[float, str]:
    ...
```

---

## 🎯 总结

本项目展现了**现代化AI应用开发**的最佳实践：

✅ **清晰的架构分层** - UI层、业务层、配置层、数据层  
✅ **模块化设计** - 单一职责，易于测试和维护  
✅ **配置驱动** - 灵活调整，无需修改代码  
✅ **完善的文档** - 降低学习成本，便于团队协作  
✅ **安全保障** - 敏感信息管理，数据隐私保护  
✅ **可扩展性** - 支持新模型、新Prompt、新评估维度  

这是一个**生产就绪**的Prompt工程项目架构！🎉
