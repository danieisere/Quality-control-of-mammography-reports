# 数据路径配置说明

## 📂 三个核心路径

在 `.env` 文件中，有三个重要的数据路径配置：

### 1️⃣ **RAW_DATA_PATH** - 原始数据路径

```env
RAW_DATA_PATH=data/raw/乳腺钼靶报告-100份(1).xlsx
```

**作用**：
- 指向从医院或系统导出的**原始Excel文件**
- 这个文件是数据的**源头**，不应该被修改
- 作为备份保留，随时可以重新处理

**使用场景**：
- `scripts/preprocess_data.py` 脚本读取此文件进行预处理

---

### 2️⃣ **PROCESSED_DATA_PATH** - 处理后数据路径

```env
PROCESSED_DATA_PATH=data/processed/乳腺钼靶报告-100份(1)-处理后.xlsx
```

**作用**：
- 存放经过**预处理后的Excel文件**
- 由 `scripts/preprocess_data.py` 生成
- 将"初级医生报告"列拆分为两列：
  - `初级医生检查描述`
  - `初级医生诊断结论`

**使用场景**：
- `main.py` 和 `scripts/run_batch_review.py` 读取此文件进行AI审核

---

### 3️⃣ **OUTPUT_PATH** - 输出结果路径

```env
OUTPUT_PATH=data/output/乳腺钼靶报告_审核结果.xlsx
```

**作用**：
- 存放**AI审核的最终结果**
- 由 `main.py` 或 `scripts/run_batch_review.py` 生成
- 包含原始数据 + AI审核结果 + 一致性评估

**输出内容**：
- 原始的所有列
- 新增6列：
  - `模型的问题标注`
  - `模型的检查描述`
  - `模型的诊断结论`
  - `模型的审核说明`
  - `与审核医师一致性_描述`
  - `与审核医师一致性_诊断`

---

## 🔄 数据流转流程

```
┌─────────────────────────────┐
│   RAW_DATA_PATH             │
│   (原始Excel文件)            │
│   data/raw/*.xlsx           │
└──────────┬──────────────────┘
           │
           │ [preprocess_data.py]
           │ 拆分报告列为描述和结论
           ▼
┌─────────────────────────────┐
│   PROCESSED_DATA_PATH       │
│   (处理后Excel文件)          │
│   data/processed/*.xlsx     │
└──────────┬──────────────────┘
           │
           │ [run_batch_review.py]
           │ AI审核 + 质量评估
           ▼
┌─────────────────────────────┐
│   OUTPUT_PATH               │
│   (审核结果Excel文件)        │
│   data/output/*.xlsx        │
└─────────────────────────────┘
```

---

## ⚙️ 如何配置路径

### **方式1：使用项目内相对路径（推荐）**

```env
RAW_DATA_PATH=data/raw/乳腺钼靶报告-100份(1).xlsx
PROCESSED_DATA_PATH=data/processed/乳腺钼靶报告-100份(1)-处理后.xlsx
OUTPUT_PATH=data/output/乳腺钼靶报告_审核结果.xlsx
```

**优势**：
- ✅ 路径简洁，易于管理
- ✅ 项目迁移时无需修改配置
- ✅ 符合数据分层管理原则

**操作步骤**：
1. 将原始Excel文件复制到 `data/raw/` 目录
2. 保持默认配置不变
3. 运行脚本即可

---

### **方式2：使用绝对路径**

```env
RAW_DATA_PATH=D:\Desktop\乳腺钼靶报告-100份(1).xlsx
PROCESSED_DATA_PATH=D:\Desktop\Personal Project\乳腺钼靶报告质控\Quality control of mammography reports\data\processed\乳腺钼靶报告-100份(1)-处理后.xlsx
OUTPUT_PATH=D:\Desktop\Personal Project\乳腺钼靶报告质控\Quality control of mammography reports\data\output\乳腺钼靶报告_审核结果.xlsx
```

**适用场景**：
- 原始数据文件在其他位置，不想复制
- 需要将输出保存到特定目录

**注意**：
- ⚠️ Windows路径需要使用双反斜杠 `\\` 或正斜杠 `/`
- ⚠️ 路径中包含空格时需要确保正确转义

---

## 💡 常见问题

### Q1: 如果我不配置这些路径会怎样？

**A**: 系统会使用**默认路径**：
```python
# 默认值
RAW_DATA_PATH = "D:\Desktop\乳腺钼靶报告-100份(1).xlsx"
PROCESSED_DATA_PATH = "data/processed/乳腺钼靶报告-100份(1)-处理后.xlsx"
OUTPUT_PATH = "data/output/乳腺钼靶报告_审核结果.xlsx"
```

---

### Q2: 如何修改路径？

**A**: 
1. 复制 `.env.example` 为 `.env`
2. 用文本编辑器打开 `.env`
3. 修改对应的路径配置
4. 保存文件

```env
# 示例：修改为自定义路径
RAW_DATA_PATH=E:\医疗数据\乳腺钼靶报告.xlsx
PROCESSED_DATA_PATH=data/processed/乳腺钼靶报告-处理后.xlsx
OUTPUT_PATH=data/output/审核结果_20260607.xlsx
```

---

### Q3: 路径中的文件名可以自定义吗？

**A**: **完全可以！** 你可以使用任何文件名：

```env
RAW_DATA_PATH=data/raw/my_reports_2026.xlsx
PROCESSED_DATA_PATH=data/processed/my_reports_processed.xlsx
OUTPUT_PATH=data/output/review_results_20260607.xlsx
```

---

### Q4: 为什么需要三层数据目录？

**A**: 
- **raw/** - 原始数据（只读，不修改）→ 保证数据可追溯
- **processed/** - 预处理数据 → 避免重复预处理
- **output/** - 最终结果 → 与中间数据分离，便于管理

这种设计遵循**数据工程最佳实践**。

---

### Q5: 如果文件不存在怎么办？

**A**: 脚本会给出明确的错误提示：

```
❌ 错误：输入文件不存在: data/raw/乳腺钼靶报告-100份(1).xlsx
请确保原始Excel文件存在，或在.env文件中配置RAW_DATA_PATH
```

---

## 🎯 最佳实践建议

### ✅ **推荐做法**

1. **使用项目内的data目录**
   ```env
   RAW_DATA_PATH=data/raw/xxx.xlsx
   ```

2. **保留原始文件备份**
   - 不要删除 `data/raw/` 中的文件
   - 可以随时重新处理

3. **使用时间戳命名输出文件**
   ```env
   OUTPUT_PATH=data/output/审核结果_20260607_153000.xlsx
   ```

4. **定期清理旧的处理后文件**
   - `data/processed/` 可以定期清理
   - 但要先确认不再需要

---

### ❌ **避免的做法**

1. **不要直接修改原始文件**
   - 始终通过预处理脚本生成新文件

2. **不要将敏感数据提交到Git**
   - `data/raw/` 和 `data/output/` 已加入 `.gitignore`

3. **不要硬编码路径在代码中**
   - 始终通过 `.env` 配置

---

## 📝 配置示例

### **示例1：标准配置（推荐）**

```env
# .env 文件
DEEPSEEK_API_KEY=sk-your-api-key

# 使用项目内相对路径
RAW_DATA_PATH=data/raw/乳腺钼靶报告-100份(1).xlsx
PROCESSED_DATA_PATH=data/processed/乳腺钼靶报告-100份(1)-处理后.xlsx
OUTPUT_PATH=data/output/乳腺钼靶报告_审核结果.xlsx
```

### **示例2：自定义路径**

```env
# .env 文件
DEEPSEEK_API_KEY=sk-your-api-key

# 使用自定义路径
RAW_DATA_PATH=E:\医疗数据\2026Q2\乳腺报告.xlsx
PROCESSED_DATA_PATH=data/processed/2026Q2_processed.xlsx
OUTPUT_PATH=D:\分析报告\乳腺钼靶审核结果_20260607.xlsx
```

### **示例3：批量处理多个文件**

```env
# 可以通过修改.env文件切换不同数据集
# 批次1
RAW_DATA_PATH=data/raw/batch1.xlsx
OUTPUT_PATH=data/output/batch1_result.xlsx

# 批次2（修改后）
RAW_DATA_PATH=data/raw/batch2.xlsx
OUTPUT_PATH=data/output/batch2_result.xlsx
```

---

## 🔍 验证配置是否正确

运行以下命令测试：

```bash
# 测试预处理脚本
python scripts/preprocess_data.py

# 如果看到以下输出，说明配置正确：
# ✅ 数据预处理完成！
```

---

## 📞 需要帮助？

如果遇到路径相关问题：
1. 检查 `.env` 文件是否存在
2. 确认路径中的文件确实存在
3. 查看错误日志中的具体提示
4. 参考本文档的配置示例

---

**总结**：这三个路径配置是整个系统的**数据流核心**，正确配置它们可以确保数据处理流程顺畅运行！🎉
