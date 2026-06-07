"""
测试用例 - 评估引擎
"""
import sys
import os
import pytest

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.evaluator import Evaluator
from src.utils.config_loader import load_yaml_config


class TestEvaluator:
    """评估引擎测试类"""
    
    def setup_method(self):
        """每个测试方法执行前的设置"""
        config = load_yaml_config('config/evaluation_config.yaml')
        self.evaluator = Evaluator(config)
    
    def test_extract_birads(self):
        """测试BI-RADS提取"""
        text1 = "BI-RADS分类：4a"
        text2 = "考虑 BI-RADS 3类"
        text3 = "无明确分类"
        
        assert Evaluator.extract_birads(text1) == '4a'
        assert Evaluator.extract_birads(text2) == '3'
        assert Evaluator.extract_birads(text3) is None
    
    def test_compare_birads_flexible(self):
        """测试BI-RADS灵活比较"""
        # 完全匹配
        assert self.evaluator.compare_birads_flexible('4a', '4a') == 1.0
        
        # 良性组内匹配
        assert self.evaluator.compare_birads_flexible('2', '3') == 0.7
        
        # 恶性组内匹配
        assert self.evaluator.compare_birads_flexible('4b', '5') == 0.8
        
        # 跨组匹配
        assert self.evaluator.compare_birads_flexible('3', '4a') == 0.2
    
    def test_evaluate_consistency(self):
        """测试一致性评估"""
        model_text = "右乳外上象限见一肿块，大小约2.5cm，边缘模糊，BI-RADS分类：4a"
        gt_text = "右乳外上象限可见肿块影，大小约2.3cm，边缘欠清，BI-RADS 4a类"
        
        score, level = self.evaluator.evaluate_consistency(model_text, gt_text)
        
        assert score > 0
        assert level in ["一致", "基本一致", "不一致"]


if __name__ == "__main__":
    pytest.main([__file__, '-v'])
