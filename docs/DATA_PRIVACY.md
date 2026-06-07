# 数据隐私保护说明

## 🔒 重要声明

本项目涉及医疗数据（乳腺钼靶报告），包含患者隐私信息。**真实患者数据严禁上传到GitHub或任何公开平台**。

---

## 📂 数据目录说明

```
data/
├── raw/              # ❌ 真实原始数据（已加入.gitignore，不会上传）
├── processed/        # ❌ 真实处理后数据（已加入.gitignore，不会上传）
├── output/           # ❌ 真实审核结果（已加入.gitignore，不会上传）
└── sample/           # ✅ 脱敏示例数据（可以上传到GitHub）
```

---

## ✅ 安全做法

### 1. **使用脱敏示例数据**

我们提供了完全虚构的示例数据集：

```bash
# 生成示例数据
python scripts/generate_sample_data.py

# 示例数据位置
data/sample/sample_data.xlsx
```

**特点**：
- ✅ 完全虚构的患者ID和申请单号
- ✅ 模拟的医学报告内容（非真实病例）
- ✅ 用于代码演示和功能测试
- ✅ 可以安全上传到GitHub

---

### 2. **真实数据处理流程**

```
真实数据来源（医院系统）
    ↓
保存到本地 data/raw/ 目录
    ↓
运行预处理脚本
    ↓
生成处理后文件到 data/processed/
    ↓
运行AI审核
    ↓
输出结果到 data/output/
    ↓
所有真实数据都在本地，不上传Git
```

---

### 3. **.gitignore 保护机制**

以下文件类型已被 `.gitignore` 排除：

```gitignore
# 数据文件（患者隐私数据，严禁上传）
data/raw/*.xlsx
data/processed/*.xlsx
data/output/*.xlsx

# 环境变量（API密钥等敏感信息）
.env
```

