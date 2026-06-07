"""
测试用例 - Prompt管理器
"""
import sys
import os
import pytest

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.prompt_manager import PromptManager


class TestPromptManager:
    """Prompt管理器测试类"""
    
    def setup_method(self):
        """每个测试方法执行前的设置"""
        self.manager = PromptManager('prompts')
    
    def test_load_prompt(self):
        """测试加载Prompt模板"""
        prompt_config = self.manager.load_prompt('quality_check_prompt')
        
        assert prompt_config is not None
        assert 'name' in prompt_config
        assert 'system_role' in prompt_config
        assert 'user_template' in prompt_config
        assert 'parameters' in prompt_config
    
    def test_format_prompt(self):
        """测试格式化Prompt"""
        system_role, user_prompt = self.manager.format_prompt(
            'quality_check_prompt',
            description="测试描述",
            conclusion="测试结论"
        )
        
        assert system_role is not None
        assert user_prompt is not None
        assert "测试描述" in user_prompt
        assert "测试结论" in user_prompt
    
    def test_get_parameters(self):
        """测试获取参数配置"""
        params = self.manager.get_parameters('quality_check_prompt')
        
        assert params is not None
        assert 'temperature' in params
        assert params['temperature'] == 0.3


if __name__ == "__main__":
    pytest.main([__file__, '-v'])
