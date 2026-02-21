import os
import logging
import asyncio
from typing import AsyncIterator, Optional, List, Dict

logger = logging.getLogger(__name__)

class DeepSeekEngine:
    """
    通用大模型推理引擎 (Standalone LLM Engine)
    负责处理所有对于大模型（基础配置为 DeepSeek）的请求。可以通过环境变量或初始化参数配置。
    """
    def __init__(self, api_key: str = None, base_url: str = None, model: str = None):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        self.base_url = base_url or os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        self.model = model or os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        
        if not self.api_key:
            logger.warning("未检测到 API Key，如果继续运行将返回模拟数据 (Mocked Output)。可以通过设置 DEEPSEEK_API_KEY 环境变量来激活。")
            
    async def generate_complete(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 4000,
        system_prompt: str = None,
        timeout: float = 60.0
    ) -> str:
        if not self.api_key:
            return f"[Mock Response] 您尚未配置 DEEPSEEK_API_KEY。这是对于提示词的模拟回复：\n{prompt[:100]}..."
            
        try:
            from openai import AsyncOpenAI
        except ImportError:
            raise ImportError("Please install openai package: pip install openai")
            
        client = AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = await asyncio.wait_for(
                client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens
                ),
                timeout=timeout
            )
            return response.choices[0].message.content if response.choices else ""
        finally:
            await client.close()
