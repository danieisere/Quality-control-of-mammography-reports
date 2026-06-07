"""
API客户端 - 封装大模型API调用逻辑
"""
import os
from openai import OpenAI
from dotenv import load_dotenv
import time
import logging
from typing import Optional

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class APIClient:
    """大模型API客户端"""
    
    def __init__(self, config: dict):
        """
        初始化API客户端
        
        Args:
            config: API配置字典
        """
        self.config = config
        self.api_key = os.getenv(config.get('api_key_env', 'DEEPSEEK_API_KEY'))
        self.base_url = config.get('base_url', 'https://api.deepseek.com')
        self.model_name = config.get('model_name', 'deepseek-v4-pro')
        
        # 请求配置
        self.timeout = config.get('timeout', 30)
        self.max_retries = config.get('max_retries', 3)
        self.retry_delay = config.get('retry_delay', 2)
        self.rate_limit_delay = config.get('rate_limit_delay', 1)
        
        # 初始化OpenAI客户端
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        
        logger.info(f"API客户端初始化完成 - 模型: {self.model_name}")
    
    def call_api(self, system_role: str, user_prompt: str, 
                 parameters: Optional[dict] = None) -> Optional[str]:
        """
        调用API生成回复
        
        Args:
            system_role: 系统角色定义
            user_prompt: 用户提示词
            parameters: 模型参数（可选，覆盖默认配置）
            
        Returns:
            API返回的内容，失败返回None
        """
        # 合并参数
        model_params = self.config.get('model_params', {})
        if parameters:
            model_params.update(parameters)
        
        # 重试机制
        for attempt in range(self.max_retries):
            try:
                logger.info(f"调用API (尝试 {attempt + 1}/{self.max_retries})...")
                
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_role},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=model_params.get('temperature', 0.3),
                    max_tokens=model_params.get('max_tokens', 2000),
                    top_p=model_params.get('top_p', 0.9)
                )
                
                result = response.choices[0].message.content
                logger.info("API调用成功")
                
                # 限流延迟
                time.sleep(self.rate_limit_delay)
                
                return result
                
            except Exception as e:
                logger.error(f"API调用失败 (尝试 {attempt + 1}/{self.max_retries}): {e}")
                
                if attempt < self.max_retries - 1:
                    logger.info(f"等待 {self.retry_delay} 秒后重试...")
                    time.sleep(self.retry_delay)
                else:
                    logger.error("达到最大重试次数，放弃调用")
                    return None
    
    def batch_call(self, prompts: list, callback=None) -> list:
        """
        批量调用API
        
        Args:
            prompts: Prompt列表，每个元素为(system_role, user_prompt)元组
            callback: 回调函数，处理每个结果
            
        Returns:
            结果列表
        """
        results = []
        
        for idx, (system_role, user_prompt) in enumerate(prompts):
            logger.info(f"处理第 {idx + 1}/{len(prompts)} 个请求...")
            
            result = self.call_api(system_role, user_prompt)
            results.append(result)
            
            if callback:
                callback(idx, result)
        
        return results
