"""
Amazon Listing Generator - 集成PromptGenerator和LLM

这个模块展示了如何使用PromptGenerator生成提示词，
然后调用ChatGPT API生成实际的Amazon产品列表内容。
"""
import json
import time
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIModel

from .prompt_generator import PromptGenerator
from .enums import ToneEnum, ChatGptLanguageEnum, BrandPositionEnum


@dataclass
class GenerationResult:
    """生成结果数据类"""
    content: Any  # 生成的内容（可以是字符串或列表）
    cost: float  # API调用成本（如果可用）
    duration: float  # 生成耗时（秒）
    prompt: str  # 使用的提示词


@dataclass
class ListingContent:
    """完整的产品列表内容"""
    title: Optional[GenerationResult] = None
    description: Optional[GenerationResult] = None
    bullet_points: Optional[GenerationResult] = None
    posts: Optional[GenerationResult] = None


class ListingGenerator:
    """
    Amazon产品列表生成器
    
    使用ChatGPT生成标题、描述、要点和社交媒体帖子
    """
    
    DEFAULT_TEMPERATURE = 0.7
    DEFAULT_ATTEMPTS = 3
    THROTTLING_SLEEP_DURATION = 3
    
    def __init__(
        self,
        model: Optional[OpenAIModel] = None,
        temperature: float = DEFAULT_TEMPERATURE
    ):
        """
        初始化生成器
        
        Args:
            model: OpenAI模型实例，如果为None则使用默认配置
            temperature: 生成的随机性（0-1，越高越随机）
        """
        self.prompt_generator = PromptGenerator()
        self.temperature = temperature
        
        # 如果没有提供模型，使用默认配置
        if model is None:
            from utils.llm import chat_model
            self.model = chat_model
        else:
            self.model = model
        
        # 创建Agent实例
        self.agent = Agent(model=self.model)
    
    async def generate(
        self,
        characteristics: List[str],
        keywords: List[str],
        language: ChatGptLanguageEnum = ChatGptLanguageEnum.ENGLISH,
        optional_keywords: Optional[List[str]] = None,
        brand_name: Optional[str] = None,
        brand_position: Optional[BrandPositionEnum] = None,
        product_name: Optional[str] = None,
        tone: ToneEnum = ToneEnum.FORMAL,
        target_audience: Optional[List[str]] = None,
        words_to_avoid: Optional[List[str]] = None,
        product_title: Optional[str] = None,
        bullet_points: Optional[List[str]] = None,
        attempts: int = DEFAULT_ATTEMPTS,
        generate_title: bool = True,
        generate_description: bool = True,
        generate_bullet_points: bool = True,
        generate_posts: bool = True,
    ) -> ListingContent:
        """
        生成完整的Amazon产品列表内容
        
        Args:
            characteristics: 产品特征（必填）
            keywords: 主关键词（必填）
            language: 生成语言
            optional_keywords: 可选关键词
            brand_name: 品牌名称
            brand_position: 品牌位置
            product_name: 产品名称
            tone: 语气风格
            target_audience: 目标受众
            words_to_avoid: 避免使用的词汇
            product_title: 产品标题（用于生成帖子）
            bullet_points: 产品要点（用于生成帖子）
            attempts: 重试次数
            generate_title: 是否生成标题
            generate_description: 是否生成描述
            generate_bullet_points: 是否生成要点
            generate_posts: 是否生成帖子
            
        Returns:
            ListingContent对象，包含所有生成的内容
        """
        result = ListingContent()
        
        # 生成标题
        if generate_title:
            prompt = self.prompt_generator.generate_title_prompt(
                characteristics=characteristics,
                keywords=keywords,
                brand_name=brand_name,
                brand_position=brand_position,
                product_name=product_name,
                tone_enum=tone,
                target_audience=target_audience,
                words_to_avoid=words_to_avoid,
                language=language,
            )
            result.title = await self._call_llm_with_retry(prompt, "title", attempts)
        
        # 生成描述
        if generate_description:
            prompt = self.prompt_generator.generate_description_prompt(
                characteristics=characteristics,
                keywords=keywords,
                optional_keywords=optional_keywords,
                brand_name=brand_name,
                product_name=product_name,
                tone_enum=tone,
                target_audience=target_audience,
                words_to_avoid=words_to_avoid,
                language=language,
            )
            result.description = await self._call_llm_with_retry(prompt, "description", attempts)
        
        # 生成要点
        if generate_bullet_points:
            prompt = self.prompt_generator.generate_bullet_points_prompt(
                characteristics=characteristics,
                keywords=keywords,
                optional_keywords=optional_keywords,
                product_name=product_name,
                tone_enum=tone,
                target_audience=target_audience,
                words_to_avoid=words_to_avoid,
                language=language,
            )
            result.bullet_points = await self._call_llm_with_retry(prompt, "bullets", attempts)
        
        # 生成帖子
        if generate_posts and product_title and bullet_points:
            prompt = self.prompt_generator.generate_posts_prompt(
                product_title=product_title,
                bullet_points=bullet_points,
            )
            result.posts = await self._call_llm_with_retry(prompt, "posts", attempts)
        
        return result
    
    async def _call_llm_with_retry(
        self,
        prompt: str,
        section: str,
        max_attempts: int
    ) -> Optional[GenerationResult]:
        """
        调用LLM并实现重试机制
        
        Args:
            prompt: 提示词
            section: 内容类型（title/description/bullets/posts）
            max_attempts: 最大重试次数
            
        Returns:
            GenerationResult或None
        """
        for attempt in range(1, max_attempts + 1):
            try:
                start_time = time.time()
                
                # 调用Agent运行
                result = await self.agent.run(prompt)
                
                duration = time.time() - start_time
                
                # 格式化响应
                content = self._format_response(result.data, section)
                
                return GenerationResult(
                    content=content,
                    cost=0.0,  # pydantic_ai可能不直接提供cost信息
                    duration=duration,
                    prompt=prompt
                )
                
            except Exception as e:
                print(f"Attempt {attempt}/{max_attempts} failed for {section}: {str(e)}")
                
                if attempt < max_attempts:
                    # 等待后重试
                    await self._async_sleep(self.THROTTLING_SLEEP_DURATION * attempt)
                else:
                    print(f"All attempts failed for {section}")
                    return None
        
        return None
    
    def _format_response(self, response_text: str, section: str) -> Any:
        """
        格式化ChatGPT响应
        
        Args:
            response_text: ChatGPT返回的文本
            section: 内容类型
            
        Returns:
            格式化后的内容
        """
        # 移除可能的markdown代码块标记
        clean_text = response_text.strip()
        if clean_text.startswith("```json"):
            clean_text = clean_text[7:]  # 移除```json
        if clean_text.startswith("```"):
            clean_text = clean_text[3:]  # 移除```
        if clean_text.endswith("```"):
            clean_text = clean_text[:-3]  # 移除```
        
        clean_text = clean_text.strip()
        
        # 解析JSON
        try:
            data = json.loads(clean_text)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON response: {e}\nResponse: {clean_text}")
        
        # 根据类型格式化
        if section == "bullets":
            if not isinstance(data, list):
                raise ValueError(f"Expected list for bullets, got {type(data)}")
            
            return [f"{item['feature']}: {item['description']}" for item in data]
        
        elif section == "posts":
            if not isinstance(data, list):
                raise ValueError(f"Expected list for posts, got {type(data)}")
            
            return [item['description'] for item in data]
        
        else:  # title or description
            if not isinstance(data, dict) or 'value' not in data:
                raise ValueError(f"Expected dict with 'value' key, got {data}")
            
            return data['value']
    
    async def _async_sleep(self, seconds: float):
        """异步睡眠"""
        import asyncio
        await asyncio.sleep(seconds)
    
    def generate_sync(self, *args, **kwargs) -> ListingContent:
        """
        同步版本的generate方法
        
        适用于不使用异步的场景
        """
        import asyncio
        return asyncio.run(self.generate(*args, **kwargs))





