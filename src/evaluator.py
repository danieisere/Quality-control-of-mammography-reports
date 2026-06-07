"""
评估引擎 - 负责评估模型输出与审核医师结果的一致性
"""
import re
from sentence_transformers import SentenceTransformer, util
from typing import Tuple, Dict


class Evaluator:
    """报告质量评估引擎"""
    
    def __init__(self, config: dict):
        """
        初始化评估引擎
        
        Args:
            config: 评估配置字典
        """
        self.config = config
        
        # 加载语义相似度模型
        model_name = config.get('semantic_similarity', {}).get(
            'model', 
            'paraphrase-multilingual-MiniLM-L12-v2'
        )
        self.sim_model = SentenceTransformer(model_name)
        
        # 提取配置参数
        eval_config = config.get('birads_matching', {})
        self.benign_categories = set(eval_config.get('benign_categories', ['1', '2', '3']))
        self.malignant_categories = set(eval_config.get('malignant_categories', 
                                                        ['4a', '4b', '4c', '5', '6']))
        
        signs_config = config.get('key_signs_matching', {})
        self.signs_vocabulary = signs_config.get('signs_vocabulary', [])
        
        location_config = config.get('location_size_matching', {})
        self.size_tolerance = location_config.get('size_tolerance', 0.5)
        self.max_compare_count = location_config.get('max_compare_count', 3)
        
        term_config = config.get('terminology_standardization', {})
        self.standard_terms = term_config.get('standard_terms', [])
        
        # 一致性等级阈值
        levels_config = config.get('consistency_levels', {})
        self.consistent_threshold = levels_config.get('consistent', 85)
        self.basically_consistent_threshold = levels_config.get('basically_consistent', 60)
    
    @staticmethod
    def extract_birads(text: str) -> str:
        """
        从文本中提取BI-RADS分类
        
        Args:
            text: 报告文本
            
        Returns:
            BI-RADS分类字符串，未找到返回None
        """
        match = re.search(r'BI-RADS[：:]\s*(\d+[a-c]?)', text, re.IGNORECASE)
        if match:
            return match.group(1).lower()
        return None
    
    def compare_birads_flexible(self, model_b: str, gt_b: str) -> float:
        """
        灵活比较BI-RADS分类
        
        Args:
            model_b: 模型输出的BI-RADS分类
            gt_b: 真实值的BI-RADS分类
            
        Returns:
            相似度分数 (0-1)
        """
        if model_b == gt_b:
            return 1.0
        
        # 定义等价组
        if model_b in self.benign_categories and gt_b in self.benign_categories:
            return 0.7
        if model_b in self.malignant_categories and gt_b in self.malignant_categories:
            return 0.8
        
        return 0.2
    
    def compare_key_signs(self, model_text: str, gt_text: str) -> float:
        """
        比较关键征象的匹配度
        
        Args:
            model_text: 模型生成的文本
            gt_text: 真实值文本
            
        Returns:
            Jaccard相似度分数 (0-1)
        """
        model_set = set([s for s in self.signs_vocabulary if s in model_text])
        gt_set = set([s for s in self.signs_vocabulary if s in gt_text])
        
        if not gt_set:
            return 1.0
        
        inter = len(model_set & gt_set)
        union = len(model_set | gt_set)
        return inter / union if union > 0 else 1.0
    
    def compare_location_size(self, m_text: str, g_text: str) -> float:
        """
        比较位置和尺寸的匹配度
        
        Args:
            m_text: 模型生成的文本
            g_text: 真实值文本
            
        Returns:
            匹配分数 (0-1)
        """
        m_size = re.findall(r'(\d+\.?\d*)\s*[cC][mM]', m_text)
        g_size = re.findall(r'(\d+\.?\d*)\s*[cC][mM]', g_text)
        
        if not g_size:
            return 1.0
        
        match_count = 0
        for ms, gs in zip(m_size[:self.max_compare_count], g_size[:self.max_compare_count]):
            if abs(float(ms) - float(gs)) <= self.size_tolerance:
                match_count += 1
        
        return match_count / max(len(g_size[:self.max_compare_count]), 1)
    
    def compare_terminology(self, m_text: str, g_text: str) -> float:
        """
        比较术语规范性
        
        Args:
            m_text: 模型生成的文本
            g_text: 真实值文本
            
        Returns:
            术语命中率 (0-1)
        """
        m_count = sum(1 for t in self.standard_terms if t in m_text)
        g_count = sum(1 for t in self.standard_terms if t in g_text)
        
        if g_count == 0:
            return 1.0
        
        return min(m_count / g_count, 1.0)
    
    def evaluate_consistency(self, model_text: str, gt_text: str) -> Tuple[float, str]:
        """
        综合评估一致性
        
        Args:
            model_text: 模型生成的完整报告文本
            gt_text: 审核医师的完整报告文本
            
        Returns:
            (score, level) 元组，包含分数和一致性等级
        """
        score = 0.0
        
        # 1. 语义相似度（权重由配置决定）
        emb1 = self.sim_model.encode(model_text, convert_to_tensor=True)
        emb2 = self.sim_model.encode(gt_text, convert_to_tensor=True)
        sim_score = util.pytorch_cos_sim(emb1, emb2).item()
        weight = self.config.get('semantic_similarity', {}).get('weight', 20)
        score += sim_score * weight
        
        # 2. BI-RADS分类匹配
        model_birads = self.extract_birads(model_text)
        gt_birads = self.extract_birads(gt_text)
        birads_score = self.compare_birads_flexible(model_birads, gt_birads)
        weight = self.config.get('birads_matching', {}).get('weight', 30)
        score += birads_score * weight
        
        # 3. 关键征象匹配
        signs_score = self.compare_key_signs(model_text, gt_text)
        weight = self.config.get('key_signs_matching', {}).get('weight', 25)
        score += signs_score * weight
        
        # 4. 位置/大小匹配
        location_score = self.compare_location_size(model_text, gt_text)
        weight = self.config.get('location_size_matching', {}).get('weight', 15)
        score += location_score * weight
        
        # 5. 术语规范性
        term_score = self.compare_terminology(model_text, gt_text)
        weight = self.config.get('terminology_standardization', {}).get('weight', 10)
        score += term_score * weight
        
        # 确定一致性等级
        if score >= self.consistent_threshold:
            level = "一致"
        elif score >= self.basically_consistent_threshold:
            level = "基本一致"
        else:
            level = "不一致"
        
        return round(score, 2), level
