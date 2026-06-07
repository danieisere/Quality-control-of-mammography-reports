# 评估指标说明

## 评估框架概述

本系统采用**多维度加权评分**机制评估模型输出与审核医师结果的一致性，总分100分。

## 评估维度详解

### 1. 语义相似度 (20分)

**技术实现**：
- 使用 `paraphrase-multilingual-MiniLM-L12-v2` 模型生成文本嵌入
- 计算余弦相似度
- 得分 = 相似度 × 20

**优势**：
- 捕捉语义层面的相似性，而非仅字面匹配
- 支持多语言（中英文混合场景）
- 轻量级模型，推理速度快

**局限**：
- 对专业术语的敏感性有限
- 需要配合其他维度综合评估

**配置**：
```yaml
semantic_similarity:
  weight: 20
  model: "paraphrase-multilingual-MiniLM-L12-v2"
```

---

### 2. BI-RADS分类匹配 (30分)

**评估逻辑**：
- 从文本中提取BI-RADS分类（正则表达式）
- 采用灵活匹配策略：
  - **完全匹配**：1.0分（如 4a vs 4a）
  - **良性组内匹配**：0.7分（如 2 vs 3，均属良性）
  - **恶性组内匹配**：0.8分（如 4b vs 4c，均属恶性）
  - **跨组匹配**：0.2分（如 3 vs 4a）

**等价组定义**：
```yaml
benign_categories: ["1", "2", "3"]
malignant_categories: ["4a", "4b", "4c", "5", "6"]
```

**临床意义**：
- BI-RADS分类直接决定后续诊疗方案
- 组内误差可接受，跨组误差需重点关注

**得分计算**：
```python
score = birads_similarity × 30
```

---

### 3. 关键征象匹配 (25分)

**征象词库**：
```yaml
signs_vocabulary:
  - "肿块"
  - "结节"
  - "钙化"
  - "结构扭曲"
  - "不对称致密"
  - "淋巴结"
  - "分叶"
  - "毛刺"
```

**计算方法**：Jaccard相似度
```
Jaccard = |模型征象 ∩ GT征象| / |模型征象 ∪ GT征象|
得分 = Jaccard × 25
```

**示例**：
- 模型检测到：[肿块, 钙化, 分叶]
- GT包含：[肿块, 钙化, 毛刺]
- 交集：[肿块, 钙化] → 2个
- 并集：[肿块, 钙化, 分叶, 毛刺] → 4个
- Jaccard = 2/4 = 0.5
- 得分 = 0.5 × 25 = 12.5分

**扩展性**：可根据需要扩充征象词库

---

### 4. 位置/大小匹配 (15分)

**提取规则**：
- 正则表达式匹配尺寸信息：`(\d+\.?\d*)\s*[cC][mM]`
- 最多比较前3个尺寸数值

**容差设置**：
```yaml
size_tolerance: 0.5  # cm
```

**匹配逻辑**：
```python
match_count = 0
for model_size, gt_size in zip(model_sizes[:3], gt_sizes[:3]):
    if abs(model_size - gt_size) <= 0.5:
        match_count += 1

score = (match_count / max(gt_count, 1)) × 15
```

**示例**：
- 模型：1.2cm, 2.5cm, 0.8cm
- GT：1.3cm, 2.4cm, 0.9cm
- 所有差值均 ≤ 0.5cm → 3/3匹配
- 得分 = 1.0 × 15 = 15分

---

### 5. 术语规范性 (10分)

**标准术语表**：
```yaml
standard_terms:
  - "集群分布"
  - "细小多形性"
  - "粗大钙化"
  - "边缘模糊"
  - "边缘遮蔽"
  - "晕征"
  - "星芒状"
```

**计算方法**：
```python
model_term_count = sum(1 for term in standard_terms if term in model_text)
gt_term_count = sum(1 for term in standard_terms if term in gt_text)

if gt_term_count == 0:
    score = 10
else:
    ratio = min(model_term_count / gt_term_count, 1.0)
    score = ratio × 10
```

**目的**：
- 鼓励使用BI-RADS标准术语
- 提升报告的专业性和规范性

---

## 一致性等级划分

| 等级 | 分数范围 | 说明 |
|------|---------|------|
| **一致** | ≥85分 | 模型输出与审核医师高度一致，可直接采用 |
| **基本一致** | 60-84分 | 存在 minor 差异，需人工复核 |
| **不一致** | <60分 | 存在重大差异，必须人工审核 |

**阈值配置**：
```yaml
consistency_levels:
  consistent: 85
  basically_consistent: 60
  inconsistent: 0
```

---

## 评估流程

```mermaid
graph TD
    A[输入模型文本和GT文本] --> B[提取BI-RADS分类]
    A --> C[计算语义相似度]
    A --> D[提取关键征象]
    A --> E[提取尺寸信息]
    A --> F[统计标准术语]
    
    B --> G[BI-RADS匹配评分]
    C --> H[语义相似度评分]
    D --> I[征象匹配评分]
    E --> J[位置大小评分]
    F --> K[术语规范性评分]
    
    G --> L[加权求和]
    H --> L
    I --> L
    J --> L
    K --> L
    
    L --> M{总分判定}
    M -->|≥85| N[一致]
    M -->|60-84| O[基本一致]
    M -->|<60| P[不一致]
```

---

## 自定义评估策略

### 调整权重

修改 `config/evaluation_config.yaml` 中的权重配置：

```yaml
evaluation:
  semantic_similarity:
    weight: 25  # 原20，提升语义重要性
  birads_matching:
    weight: 25  # 原30，降低BI-RADS权重
  # ... 其他维度
```

**注意**：所有权重之和应保持为100。

### 扩展词库

根据实际需求添加新的征象或术语：

```yaml
key_signs_matching:
  signs_vocabulary:
    - "原有征象..."
    - "新征象1"
    - "新征象2"
```

### 自定义评估函数

在 `src/evaluator.py` 中添加新的评估方法：

```python
def evaluate_custom_dimension(self, model_text: str, gt_text: str) -> float:
    """自定义评估维度"""
    # 实现逻辑
    return score
```

然后在 `evaluate_consistency` 中调用。

---

## 评估结果解读

### 示例输出

```
患者ID: 001
与审核医师一致性_描述: 基本一致
与审核医师一致性_诊断: 一致
一致性分数_描述: 72.5
一致性分数_诊断: 88.3
```

### 分析建议

1. **一致性 ≥85分**：
   - ✅ 模型表现优秀
   - 可作为辅助诊断参考
   - 持续监控稳定性

2. **一致性 60-84分**：
   - ⚠️ 需要人工复核
   - 分析差异原因（术语？BI-RADS？）
   - 考虑优化Prompt或评估参数

3. **一致性 <60分**：
   - ❌ 模型输出不可靠
   - 必须人工审核
   - 记录案例用于模型改进

---

## 局限性说明

1. **依赖GT质量**：评估准确性取决于审核医师标注的质量
2. **词库覆盖度**：征象和术语词库需要持续完善
3. **上下文理解**：当前评估基于文本匹配，未深入理解医学逻辑
4. **个体差异**：不同医师可能有合理的诊断差异

---

## 未来改进方向

1. **引入专家打分**：结合人工评估校准自动评分
2. **深度学习评估**：训练专用的评估模型
3. **细粒度分析**：按错误类型分类统计
4. **纵向追踪**：跟踪同一病例的历史审核记录
5. **可解释性增强**：提供详细的评分依据

---

## 参考资料

- [BI-RADS分类标准](https://www.acr.org/Clinical-Resources/Reporting-and-Data-Systems/Bi-Rads)
- [Sentence Transformers文档](https://www.sbert.net/)
- [医疗AI评估最佳实践](link-to-paper)
