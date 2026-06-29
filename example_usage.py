"""
Example usage of the PromptGenerator class

This script demonstrates how to use the PromptGenerator to create prompts
for Amazon product listings.
"""
from prompts import PromptGenerator, ToneEnum, ChatGptLanguageEnum, BrandPositionEnum


def example_title_prompt():
    """Example: Generate a title prompt"""
    generator = PromptGenerator()
    
    prompt = generator.generate_title_prompt(
        characteristics=['防水', 'IPX7级', '长续航30小时', '主动降噪'],
        keywords=['蓝牙耳机', '运动', '降噪'],
        brand_name='SoundPro',
        brand_position=BrandPositionEnum.START,
        product_name='运动蓝牙耳机Pro',
        tone_enum=ToneEnum.CASUAL,
        target_audience=['运动爱好者', '健身达人', '通勤族'],
        words_to_avoid=['便宜', '低端'],
        language=ChatGptLanguageEnum.CHINESE
    )
    
    print("=" * 80)
    print("标题提示词 (Title Prompt)")
    print("=" * 80)
    print(prompt)
    print("\n")


def example_description_prompt():
    """Example: Generate a description prompt"""
    generator = PromptGenerator()
    
    prompt = generator.generate_description_prompt(
        characteristics=['防水', 'IPX7级', '长续航30小时', '主动降噪', '舒适佩戴'],
        keywords=['蓝牙耳机', '运动', '降噪'],
        optional_keywords=['通勤', '健身房', '跑步', '音质'],
        brand_name='SoundPro',
        product_name='运动蓝牙耳机Pro',
        tone_enum=ToneEnum.CASUAL,
        target_audience=['运动爱好者', '健身达人'],
        words_to_avoid=['便宜', '低端'],
        language=ChatGptLanguageEnum.CHINESE
    )
    
    print("=" * 80)
    print("描述提示词 (Description Prompt)")
    print("=" * 80)
    print(prompt)
    print("\n")


def example_bullet_points_prompt():
    """Example: Generate bullet points prompt"""
    generator = PromptGenerator()
    
    prompt = generator.generate_bullet_points_prompt(
        characteristics=['防水', 'IPX7级', '长续航30小时', '主动降噪'],
        keywords=['蓝牙耳机', '运动', '降噪'],
        optional_keywords=['通勤', '健身房'],
        product_name='运动蓝牙耳机Pro',
        tone_enum=ToneEnum.CASUAL,
        target_audience=['运动爱好者', '健身达人'],
        words_to_avoid=['便宜', '低端'],
        language=ChatGptLanguageEnum.CHINESE
    )
    
    print("=" * 80)
    print("要点提示词 (Bullet Points Prompt)")
    print("=" * 80)
    print(prompt)
    print("\n")


def example_posts_prompt():
    """Example: Generate posts prompt"""
    generator = PromptGenerator()
    
    prompt = generator.generate_posts_prompt(
        product_title='SoundPro 运动蓝牙耳机 降噪 IPX7防水 30小时续航 舒适佩戴 健身跑步通勤',
        bullet_points=[
            'IPX7防水设计: 无论大雨倾盆还是汗如雨下，IPX7级防水让你畅快运动，无惧水溅',
            '30小时超长续航: 一次充电支持30小时连续播放，通勤健身一周无忧',
            '主动降噪技术: 智能降噪芯片阻隔环境噪音，让你沉浸在音乐的世界',
            '舒适佩戴体验: 人体工学设计，柔软耳塞，长时间佩戴不压耳',
            '稳定蓝牙连接: 蓝牙5.3技术，连接稳定，音质清晰无延迟'
        ]
    )
    
    print("=" * 80)
    print("帖子提示词 (Posts Prompt)")
    print("=" * 80)
    print(prompt)
    print("\n")


def example_english_prompt():
    """Example: Generate an English title prompt"""
    generator = PromptGenerator()
    
    prompt = generator.generate_title_prompt(
        characteristics=['Waterproof', 'IPX7 Rating', '30-Hour Battery', 'Active Noise Cancelling'],
        keywords=['Bluetooth Earbuds', 'Sports', 'Noise Cancelling'],
        brand_name='SoundPro',
        brand_position=BrandPositionEnum.START,
        product_name='Sports Bluetooth Earbuds Pro',
        tone_enum=ToneEnum.PROFESSIONAL,
        target_audience=['Athletes', 'Fitness Enthusiasts', 'Commuters'],
        words_to_avoid=['cheap', 'low-quality'],
        language=ChatGptLanguageEnum.ENGLISH
    )
    
    print("=" * 80)
    print("英文标题提示词 (English Title Prompt)")
    print("=" * 80)
    print(prompt)
    print("\n")


def main():
    """Run all examples"""
    print("\n" + "=" * 80)
    print("PromptGenerator 使用示例 (Usage Examples)")
    print("=" * 80 + "\n")
    
    example_title_prompt()
    example_description_prompt()
    example_bullet_points_prompt()
    example_posts_prompt()
    example_english_prompt()
    
    print("=" * 80)
    print("示例完成！(Examples completed!)")
    print("=" * 80)


if __name__ == '__main__':
    main()





