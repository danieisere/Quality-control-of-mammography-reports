# 乳腺钼靶报告质控系统

> ⚠️ **数据隐私声明**：本项目涉及医疗数据，真实患者数据严禁上传到GitHub。仓库中仅包含完全虚构的示例数据。详情请查阅 [数据隐私保护说明](docs/DATA_PRIVACY.md)。

基于大语言模型的乳腺钼靶影像报告自动化质量控制系统。

## 📋 项目简介

本项目利用DeepSeek大模型对初级医生书写的乳腺钼靶影像报告进行自动化审核，包括：
- **问题标注**：识别报告中的描述不准确、诊断遗漏、BI-RADS分类不当等问题
- **报告重写**：按照专业标准重新撰写规范的检查描述和诊断结论
- **质量评估**：与审核医师结果对比，评估一致性等级

## 🔒 数据安全

**重要提示**：
- ✅ 本仓库仅包含**完全虚构的示例数据**（`data/sample/`）
- ❌ **真实患者数据已被 `.gitignore` 排除**，不会上传到GitHub
- 📖 详细的数据隐私保护措施请查看：[docs/DATA_PRIVACY.md](docs/DATA_PRIVACY.md)

**使用建议**：
1. 克隆本仓库后，使用 `scripts/generate_sample_data.py` 生成示例数据
2. 真实数据请放在本地 `data/raw/` 目录（不会被Git跟踪）
3. 不要在Issue、PR或讨论中分享真实患者信息

## 🏗️ 项目架构

```
Quality control of mammography reports/
├── prompts/                    # Prompt模板目录
│   └── quality_check_prompt.yaml
├── config/                     # 配置文件
│   ├── api_config.yaml
│   └── evaluation_config.yaml
├── src/                        # 源代码
│   ├── prompt_manager.py      # Prompt管理器
│   ├── api_client.py          # API客户端
│   ├── report_processor.py    # 报告处理器
│   ├── evaluator.py           # 评估引擎
│   └── utils/                 # 工具函数
├── data/                       # 数据目录
│   ├── raw/                   # 原始数据
│   ├── processed/             # 处理后数据
│   └── output/                # 输出结果
├── scripts/                    # 脚本文件
│   ├── preprocess_data.py     # 数据预处理
│   └── run_batch_review.py    # 批量审核
├── tests/                      # 测试用例
├── docs/                       # 文档
├── main.py                     # 主入口
├── requirements.txt            # 依赖包
└── .env.example               # 环境变量模板
```

## 🚀 快速开始

### 📌 两种启动方式

**方式1：使用示例数据（推荐首次测试）** - 无需准备真实数据，立即运行  
**方式2：使用真实数据（生产环境）** - 需要准备真实的乳腺钼靶报告数据

---

### 方式1：使用示例数据

#### Step 1: 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd "Quality control of mammography reports"

# 创建虚拟环境（推荐）
python -m venv venv
venv\Scripts\activate     # Windows
# source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt
```

#### Step 2: 配置API密钥

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env文件，填入你的DeepSeek API密钥
# DEEPSEEK_API_KEY=sk-your-api-key-here
```

> 💡 **如何获取API密钥？**  
> 访问 [DeepSeek开放平台](https://platform.deepseek.com/) 注册并创建API Key

#### Step 3: 生成示例数据

```bash
python scripts/generate_sample_data.py
```

这会生成10条完全虚构的乳腺钼靶报告数据到 `data/sample/sample_data.xlsx`

#### Step 4: 执行批量审核

```bash
# 直接运行，程序会自动检测并使用示例数据
python main.py

# 或使用交互式脚本
python scripts/run_batch_review.py
```

**自动检测机制**：
```
程序启动 → 检查 data/processed/ 是否有真实数据
         ↓ 没有
         → 自动使用 data/sample/sample_data.xlsx
         ↓
         → 输出保存到 data/sample/sample_output.xlsx
```

你会看到提示：
```
✅ 检测到示例数据: data/sample/sample_data.xlsx
使用示例数据进行测试演示
```

---

### 方式2：使用真实数据

#### Step 1-2: 环境准备和API配置

同方式1。

#### Step 3: 准备数据

将原始Excel文件放入 `data/raw/` 目录：
```
data/raw/乳腺钼靶报告-100份(1).xlsx
```

**Excel格式要求**：
- 必须包含列：`患者ID`, `申请单号`, `初级医生报告`, `审核医师检查描述`, `审核医师诊断结论`

#### Step 4: 数据预处理

```bash
python scripts/preprocess_data.py
```

生成处理后的文件到 `data/processed/` 目录。

#### Step 5: 执行批量审核

```bash
python scripts/run_batch_review.py
```

选择处理模式（建议先选1测试）。

---

## 📊 查看结果

### 使用示例数据时
```
data/sample/sample_output.xlsx
```

### 使用真实数据时
```
data/output/乳腺钼靶报告_审核结果.xlsx
```

**输出包含**：
- 原始数据列
- `模型的问题标注` - AI识别的问题
- `模型的检查描述` - AI重写的描述
- `模型的诊断结论` - AI重写的结论
- `模型的审核说明` - AI的修改理由
- `与审核医师一致性_描述/诊断` - 一致性评估

## 📊 核心功能

### Prompt管理
- YAML格式配置Prompt模板
- 支持变量替换和参数调优
- 便于版本管理和A/B测试

### API调用
- 自动重试机制
- 限流控制
- 错误处理和日志记录

### 质量评估
多维度评估模型输出与审核医师结果的一致性：
- **语义相似度** (20分)：基于SentenceTransformer的文本嵌入相似度
- **BI-RADS分类匹配** (30分)：灵活的分类等价组匹配
- **关键征象匹配** (25分)：Jaccard相似度计算
- **位置/大小匹配** (15分)：数值容差比较
- **术语规范性** (10分)：标准术语命中率

### 一致性等级
- **一致**：≥85分
- **基本一致**：60-84分
- **不一致**：<60分

## 🔧 配置说明

### API配置 (`config/api_config.yaml`)
```yaml
api:
  provider: "deepseek"
  base_url: "https://api.deepseek.com"
  model_name: "deepseek-v4-pro"
  
request:
  timeout: 30
  max_retries: 3
  rate_limit_delay: 1
```

### 评估配置 (`config/evaluation_config.yaml`)
可调整各评估维度的权重和阈值。

### Prompt模板 (`prompts/quality_check_prompt.yaml`)
可自定义系统角色、用户提示词和输出格式。

## 📝 输出格式

审核结果以XML格式返回：
``xml
<审核结果>
  <问题标注>...</问题标注>
  <重写报告>
    <检查描述>...</检查描述>
    <诊断结论>...</诊断结论>
  </重写报告>
  <审核说明>...</审核说明>
</审核结果>
```

最终输出为Excel文件，包含：
- 模型的问题标注
- 模型重写的检查描述和诊断结论
- 模型的审核说明
- 与审核医师的一致性评估

## 🧪 测试

### 运行单元测试

```bash
# 运行所有测试
pytest tests/

# 显示详细输出
pytest tests/ -v

# 生成覆盖率报告
pytest tests/ --cov=src --cov-report=html

# 运行特定测试文件
pytest tests/test_prompt_manager.py
pytest tests/test_evaluator.py
```

### 测试覆盖范围

- ✅ Prompt管理器（加载、格式化、参数获取）
- ✅ 评估引擎（BI-RADS提取、分类比较、一致性评估）
- 🔄 API客户端（待补充）
- 🔄 报告处理器（待补充）

### 编写新测试

在 `tests/` 目录创建新的测试文件：

```python
# tests/test_your_module.py
import pytest
from src.your_module import YourClass

class TestYourClass:
    def setup_method(self):
        self.instance = YourClass()
    
    def test_something(self):
        assert self.instance.method() == expected_result
```

## 📖 文档

详细文档请查看 `docs/` 目录：

### 入门指南
- 📘 [快速开始（含示例数据）](docs/QUICK_START.md) - 5分钟上手
- 📘 [使用示例数据详细说明](docs/USING_SAMPLE_DATA.md) - 示例数据使用指南
- 📘 [项目架构详解](docs/PROJECT_STRUCTURE.md) - 目录结构说明

### 技术文档
- 📗 [Prompt设计说明](docs/PROMPT_DESIGN.md) - Prompt设计理念
- 📗 [评估指标说明](docs/EVALUATION_METRICS.md) - 评估算法详解
- 📗 [系统架构总览](docs/ARCHITECTURE_OVERVIEW.md) - 架构图和流程

### 数据安全
- 📕 [数据隐私保护](docs/DATA_PRIVACY.md) - 患者数据保护措施
- 📕 [数据路径配置](docs/DATA_PATH_CONFIG.md) - 数据管理说明


## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

本项目采用 **MIT License** - 详见 [LICENSE](LICENSE) 文件

### 主要权限
- ✅ 商业使用
- ✅ 修改代码
- ✅ 分发代码
- ✅ 私人使用

### 主要限制
- ⚠️ 需要包含原始版权声明和许可证文本
- ⚠️ 不提供任何担保

### 重要提醒
虽然代码本身是开源的，但：
- ❌ **真实患者数据受隐私保护法规约束**
- ❌ **不得将本系统用于未经授权的临床诊断**
- ❌ **使用时需遵守当地医疗法规**

详情请查阅 [数据隐私保护说明](docs/DATA_PRIVACY.md)

## 👥 联系方式

如有问题或建议，请通过以下方式联系：
- Issue Tracker: [GitHub Issues](link-to-issues)
- Email: danielzheng0301@gmail.com
