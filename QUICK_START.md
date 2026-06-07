# 快速开始指南

## 🚀 5分钟快速上手

### 📌 两种启动方式

**方式1：使用示例数据（推荐首次测试）** - 无需准备真实数据，立即运行  
**方式2：使用真实数据（生产环境）** - 需要准备真实的乳腺钼靶报告数据

---

## 🎯 方式1：使用示例数据（推荐）

### Step 1: 安装依赖（1分钟）

```bash
# 进入项目目录
cd "Quality control of mammography reports"

# 安装Python依赖包
pip install -r requirements.txt
```

---

### Step 2: 配置API密钥

```bash
# Windows PowerShell
Copy-Item .env.example .env

# 或用命令行
copy .env.example .env
```

然后用文本编辑器打开 `.env` 文件，填入你的DeepSeek API密钥：

```env
DEEPSEEK_API_KEY=sk-your-actual-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com
MODEL_NAME=deepseek-v4-pro
```

> 💡 **如何获取API密钥？**  
> 访问 [DeepSeek开放平台](https://platform.deepseek.com/) 注册并创建API Key

---

### Step 3: 生成示例数据

```bash
python scripts/generate_sample_data.py
```

成功后会在 `data/sample/` 目录生成示例数据文件：
```
data/sample/sample_data.xlsx  # 10条虚构的乳腺钼靶报告
```

> ✅ **优势**：完全虚构的数据，无隐私风险，适合GitHub展示和快速测试

---

### Step 4: 执行批量审核

```bash
# 直接运行，程序会自动检测并使用示例数据
python main.py

# 或使用交互式脚本
python scripts/run_batch_review.py
```

**自动检测逻辑**：
```
程序启动
    ↓
检查 data/processed/ 是否有真实数据
    ↓
如果没有 → 自动使用 data/sample/sample_data.xlsx
    ↓
输出结果保存到 data/sample/sample_output.xlsx
```

**你会看到类似提示**：
```
✅ 检测到示例数据: data/sample/sample_data.xlsx
使用示例数据进行测试演示
成功读取数据，共 10 条记录
```

---

## 🎯 方式2：使用真实数据

### Step 1: 安装依赖（1分钟）

```bash
pip install -r requirements.txt
```

---

### Step 2: 配置API密钥（1分钟）

同上，复制 `.env.example` 为 `.env` 并填入真实API密钥。

---

### Step 3: 准备数据（1分钟）

将你的原始Excel文件放到 `data/raw/` 目录：

```
data/raw/乳腺钼靶报告-100份(1).xlsx
```

**Excel文件格式要求**：
- 必须包含列：`患者ID`, `申请单号`, `初级医生报告`, `审核医师检查描述`, `审核医师诊断结论`
- `初级医生报告` 列应包含完整的报告文本（描述+结论）

---

### Step 4: 数据预处理（1分钟）

运行预处理脚本，拆分报告列为"检查描述"和"诊断结论"：

```bash
python scripts/preprocess_data.py
```

成功后会在 `data/processed/` 目录生成处理后的文件。

---

### Step 5: 执行批量审核（1分钟）

```bash
python scripts/run_batch_review.py
```

系统会提示你选择处理模式：

```
请选择处理模式:
1. 测试模式（处理前2份）
2. 小批量模式（处理前10份）
3. 全量模式（处理全部）

请输入选择 (1/2/3): 
```

**建议首次使用选择 `1` 进行测试**。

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

**输出文件包含以下列**：
- 原始数据列
- `模型的问题标注` - AI识别出的问题
- `模型的检查描述` - AI重写的检查描述
- `模型的诊断结论` - AI重写的诊断结论
- `模型的审核说明` - AI的修改理由
- `与审核医师一致性_描述` - 描述部分的一致性等级
- `与审核医师一致性_诊断` - 诊断结论的一致性等级

---

## ✅ 验证是否成功

看到类似输出表示成功：

```
2026-06-07 15:30:00 - __main__ - INFO - ✅ 检测到示例数据: data/sample/sample_data.xlsx
2026-06-07 15:30:00 - __main__ - INFO - 使用示例数据进行测试演示
2026-06-07 15:30:00 - __main__ - INFO - 成功读取数据，共 10 条记录
2026-06-07 15:30:00 - __main__ - INFO - 开始测试处理前2份报告...
2026-06-07 15:30:01 - __main__ - INFO - 处理第 1 / 2 份报告...
2026-06-07 15:30:01 - src.api_client - INFO - 调用API (尝试 1/3)...
2026-06-07 15:30:05 - src.api_client - INFO - API调用成功
...
2026-06-07 15:30:15 - __main__ - INFO - 批量处理完成
2026-06-07 15:30:15 - __main__ - INFO - 结果已保存至: data/sample/sample_output.xlsx

=== 处理结果统计 ===
总处理数量: 10
有效评估数量: 2

描述部分一致性分布:
一致          1
基本一致      1

批量审核完成！
```

---

## 🔧 常见问题排查

### ❌ 问题1: 找不到模块错误

```
ModuleNotFoundError: No module named 'yaml'
```

**解决**：
```bash
pip install -r requirements.txt
```

---

### ❌ 问题2: API调用失败

```
API调用失败: Authentication error
```

**解决**：
1. 检查 `.env` 文件是否存在
2. 确认 `DEEPSEEK_API_KEY` 是否正确
3. 确认API密钥未过期

---

### ❌ 问题3: 找不到数据文件

```
❌ 数据文件不存在: data/processed/乳腺钼靶报告-100份(1)-处理后.xlsx

请选择以下操作之一：
1. 运行 python scripts/generate_sample_data.py 生成示例数据
2. 将真实数据放入 data/raw/ 目录，然后运行 python scripts/preprocess_data.py
3. 在 .env 文件中配置 PROCESSED_DATA_PATH
```

**解决**：
- **如果想快速测试**：运行 `python scripts/generate_sample_data.py`
- **如果有真实数据**：先运行 `python scripts/preprocess_data.py`

---

### ❌ 问题4: Excel文件格式错误

```
KeyError: '初级医生报告'
```

**解决**：
检查Excel文件的列名是否与要求一致，确保包含：
- `患者ID`
- `申请单号`
- `初级医生报告`
- `审核医师检查描述`
- `审核医师诊断结论`

---

## 💡 进阶使用

### 方式1: 编程式调用

在你的Python代码中集成：

```python
from main import MammographyQCSystem

# 初始化系统
qc_system = MammographyQCSystem()

# 处理单份报告
result = qc_system.process_single_report(
    description="右乳外上象限见一肿块，大小约2.5cm...",
    conclusion="考虑BI-RADS 4a类",
    gt_description="右乳外上象限可见肿块影...",
    gt_conclusion="BI-RADS 4a类"
)

print(result['问题标注'])
print(result['检查描述'])
print(result['与审核医师一致性_诊断'])
```

---

### 方式2: 自定义配置

#### 调整评估权重

编辑 `config/evaluation_config.yaml`：

```yaml
evaluation:
  semantic_similarity:
    weight: 25  # 从20提升到25
  birads_matching:
    weight: 25  # 从30降低到25
```

#### 切换Prompt版本

创建新Prompt文件 `prompts/quality_check_prompt_v2.yaml`，然后修改代码：

```python
# main.py 第XX行
system_role, user_prompt = self.prompt_manager.format_prompt(
    'quality_check_prompt_v2',  # 改为新版本
    description=description,
    conclusion=conclusion
)
```

---

### 方式3: 批量处理大文件

对于大量数据（如1000+份报告），建议：

```bash
# 分批处理，避免超时
python scripts/run_batch_review.py  # 选择模式3全量处理

# 或在代码中设置更长的超时时间
# config/api_config.yaml
request:
  timeout: 60  # 从30秒增加到60秒
```

---

## 📚 深入学习

- 📖 [使用示例数据详细说明](docs/USING_SAMPLE_DATA.md)
- 📖 [项目架构详解](docs/PROJECT_STRUCTURE.md)
- 📖 [Prompt设计指南](docs/PROMPT_DESIGN.md)
- 📖 [评估指标说明](docs/EVALUATION_METRICS.md)
- 📖 [数据隐私保护](docs/DATA_PRIVACY.md)

---

## 🆘 获取帮助

遇到问题？

1. 查看日志输出，定位错误信息
2. 查阅 `docs/` 目录下的文档
3. 提交Issue到项目仓库
4. 联系项目维护者

---

## ✨ 下一步

成功运行后，你可以：

1. **分析结果**：打开输出的Excel文件，查看AI审核结果
2. **优化Prompt**：根据实际效果调整 `prompts/quality_check_prompt.yaml`
3. **调优评估**：修改 `config/evaluation_config.yaml` 中的权重
4. **扩展功能**：参考文档添加新的评估维度或支持其他模型

祝你使用愉快！🎉
