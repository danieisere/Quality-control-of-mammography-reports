"""
Prompt管理器 - 负责加载和管理Prompt模板
"""
import yaml
import os
from typing import Dict, Any


class PromptManager:
    """Prompt模板管理器"""
    
    def __init__(self, prompt_dir: str = "prompts"):
        """
        初始化Prompt管理器
        
        Args:
            prompt_dir: Prompt模板目录路径
        """
        self.prompt_dir = prompt_dir
        self.prompts = {}
        
    def load_prompt(self, prompt_name: str) -> Dict[str, Any]:
        """
        加载指定的Prompt模板
        
        Args:
            prompt_name: Prompt文件名（不含.yaml扩展名）
            
        Returns:
            Prompt配置字典
        """
        if prompt_name in self.prompts:
            return self.prompts[prompt_name]
        
        prompt_path = os.path.join(self.prompt_dir, f"{prompt_name}.yaml")
        
        if not os.path.exists(prompt_path):
            raise FileNotFoundError(f"Prompt文件不存在: {prompt_path}")
        
        with open(prompt_path, 'r', encoding='utf-8') as f:
            prompt_config = yaml.safe_load(f)
        
        self.prompts[prompt_name] = prompt_config
        return prompt_config
    
    def format_prompt(self, prompt_name: str, **kwargs) -> tuple:
        """
        格式化Prompt模板
        
        Args:
            prompt_name: Prompt文件名
            **kwargs: 模板变量
            
        Returns:
            (system_role, formatted_user_prompt) 元组
        """
        prompt_config = self.load_prompt(prompt_name)
        
        system_role = prompt_config['system_role']
        user_template = prompt_config['user_template']
        
        # 格式化用户提示词
        formatted_user_prompt = user_template.format(**kwargs)
        
        return system_role, formatted_user_prompt
    
    def get_parameters(self, prompt_name: str) -> Dict[str, Any]:
        """
        获取Prompt的参数配置
        
        Args:
            prompt_name: Prompt文件名
            
        Returns:
            参数字典
        """
        prompt_config = self.load_prompt(prompt_name)
        return prompt_config.get('parameters', {})
