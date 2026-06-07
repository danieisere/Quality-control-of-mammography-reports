# 使用示例数据快速开始

## 🎯 两种方式启动项目

### 方式1️⃣：使用示例数据（推荐用于首次测试）

**优势**：
- ✅ 无需准备真实数据
- ✅ 立即可以运行和测试
- ✅ 完全安全，无隐私风险
- ✅ 适合GitHub展示和演示

**步骤**：

```bash
# Step 1: 生成示例数据（如果还没有）
python scripts/generate_sample_data.py

# Step 2: 直接运行主程序（会自动检测并使用示例数据）
python main.py

# 或者使用交互式批处理脚本
python scripts/run_batch_review.py
```

**自动检测逻辑**：
```
程序启动
    ↓
检查 data/processed/ 目录是否有数据
    ↓
如果没有 → 检查 data/sample/ 目录
    ↓
找到 sample_data.xlsx → 自动使用示例数据
    ↓
输出结果保存到 data/sample/sample_output.xlsx
```

---

### 方式2️⃣：使用真实数据（生产环境）

**步骤**：

```bash
# Step 1: 将原始Excel文件放入 data/raw/ 目录
# 例如：data/raw/乳腺钼靶报告-100份(1).xlsx

# Step 2: 配置.env文件（可选，有默认值）
cp .env.example .env
# 编辑.env，填入API密钥和数据路径

# Step 3: 预处理数据
python scripts/preprocess_data.py

# Step 4: 运行批量审核
python scripts/run_batch_review.py
```

---

## 📊 示例数据说明

### 生成的示例数据位置
```
data/sample/sample_data.xlsx
```

### 数据特点
- **记录数**：10条虚构的乳腺钼靶报告
- **患者ID**：P0001 - P0010（虚构）
- **申请单号**：A2026000001 - A2026000010（虚构）
- **报告内容**：模拟的医学描述（非真实病例）
- **BI-RADS分类**：涵盖1-5类各种情况

### 示例数据预览

| 患者ID | 初级医生报告（部分） | 审核医师诊断 |
|--------|---------------------|-------------|
| P0001 | 右乳外上象限见一肿块... | BI-RADS 4a类 |
| P0002 | 双乳腺体呈不均匀致密型... | BI-RADS 3类 |
| P0003 | 左乳外上象限见多发钙化灶... | BI-RADS 4b类 |

---

## 🔍 验证是否使用示例数据

运行后查看日志输出：

```
✅ 检测到示例数据: data/sample/sample_data.xlsx
使用示例数据进行测试演示
成功读取数据，共 10 条记录
开始测试处理前2份报告...
```

如果看到以上信息，说明正在使用示例数据。

---

## 💡 常见问题

### Q1: 如何确认当前使用的是示例数据还是真实数据？

**A**: 查看程序启动时的日志：
- 使用示例数据：`✅ 检测到示例数据: data/sample/sample_data.xlsx`
- 使用真实数据：`成功读取数据，共 X 条记录`（无示例数据提示）

---

### Q2: 示例数据处理后的结果保存在哪里？

**A**: 
```
data/sample/sample_output.xlsx
```

---

### Q3: 我想切换回真实数据怎么办？

**A**: 有两种方式：

**方式1**：在 `.env` 文件中配置路径
```env
PROCESSED_DATA_PATH=data/processed/你的文件.xlsx
OUTPUT_PATH=data/output/你的输出.xlsx
```

**方式2**：确保 `data/processed/` 目录有处理后的文件
```bash
# 先运行预处理
python scripts/preprocess_data.py

# 再运行审核，会自动使用真实数据
python scripts/run_batch_review.py
```

---

### Q4: 示例数据的Sheet名称是什么？

**A**: 
- 示例数据：`示例数据`
- 处理后数据：`处理后数据`

代码会自动检测并选择正确的Sheet名称。

---

### Q5: 可以修改示例数据的内容吗？

**A**: 可以！编辑 `scripts/generate_sample_data.py` 中的 `sample_reports`、`sample_gt_descriptions`、`sample_gt_conclusions` 列表，然后重新运行：

```bash
python scripts/generate_sample_data.py
```

---

## 🎓 学习建议

### 对于初学者：
1. ✅ 先用示例数据熟悉整个流程
2. ✅ 观察输入输出格式
3. ✅ 理解评估指标
4. ✅ 尝试修改Prompt模板看效果变化

### 对于开发者：
1. ✅ 用示例数据进行单元测试
2. ✅ 调试代码逻辑
3. ✅ 验证新功能
4. ✅ 确认无误后再用真实数据测试

### 对于演示用途：
1. ✅ GitHub仓库展示时使用示例数据
2. ✅ 技术分享时使用示例数据
3. ✅ 教学培训时使用示例数据

---

## ⚠️ 重要提醒

**示例数据仅用于测试和演示**：
- ❌ 不应用于临床决策
- ❌ 不代表真实病例特征
- ❌ 评估结果仅供参考

**真实数据处理**：
- ✅ 必须经过伦理审查
- ✅ 需要患者知情同意
- ✅ 遵守医疗数据保护法规
- ✅ 仅在授权范围内使用

---

## 🚀 立即开始

```bash
# 一键启动（使用示例数据）
python scripts/generate_sample_data.py && python main.py
```

祝你使用愉快！🎉
