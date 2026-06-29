# ChatGPT Prompt Generator for Amazon Listings

这是一个用于生成亚马逊产品列表内容的提示词生成器，可以自动生成标题、描述、要点和社交媒体帖子的提示词。

## 功能特性

- ✅ **标题生成** - 符合Amazon政策的产品标题（180-200字符）
- ✅ **描述生成** - 详细的产品描述（1500-2000字符）
- ✅ **要点生成** - 5个产品卖点（每个190-250字符）
- ✅ **帖子生成** - 5个社交媒体帖子（每个100-290字符）
- ✅ **多语言支持** - 支持中文、英文等多种语言
- ✅ **灵活配置** - 支持自定义语气、目标受众、品牌定位等

## 文件结构

```
prompts/
├── __init__.py              # 包初始化文件
├── enums.py                 # 枚举类定义
├── prompt_generator.py      # 提示词生成器主类
├── example_usage.py         # 使用示例
└── README.md               # 本文档
```

## 快速开始

### 1. 安装依赖

```bash
# 无需额外依赖，使用Python标准库
```

### 2. 导入模块

```python
from prompts import PromptGenerator, ToneEnum, ChatGptLanguageEnum, BrandPositionEnum
```

### 3. 创建生成器实例

```python
generator = PromptGenerator()
```

## 使用示例

### 生成标题提示词

```python
prompt = generator.generate_title_prompt(
    characteristics=['防水', 'IPX7级', '长续航30小时'],
    keywords=['蓝牙耳机', '运动', '降噪'],
    brand_name='SoundPro',
    brand_position=BrandPositionEnum.START,
    product_name='运动蓝牙耳机Pro',
    tone_enum=ToneEnum.CASUAL,
    target_audience=['运动爱好者', '健身达人'],
    words_to_avoid=['便宜', '低端'],
    language=ChatGptLanguageEnum.CHINESE
)

# 将prompt发送给ChatGPT API获取生成的标题
```

### 生成描述提示词

```python
prompt = generator.generate_description_prompt(
    characteristics=['防水', 'IPX7级', '长续航30小时'],
    keywords=['蓝牙耳机', '运动', '降噪'],
    optional_keywords=['通勤', '健身房'],
    brand_name='SoundPro',
    product_name='运动蓝牙耳机Pro',
    tone_enum=ToneEnum.CASUAL,
    target_audience=['运动爱好者'],
    words_to_avoid=['便宜'],
    language=ChatGptLanguageEnum.CHINESE
)
```

### 生成要点提示词

```python
prompt = generator.generate_bullet_points_prompt(
    characteristics=['防水', 'IPX7级', '长续航30小时'],
    keywords=['蓝牙耳机', '运动', '降噪'],
    optional_keywords=['通勤', '健身房'],
    product_name='运动蓝牙耳机Pro',
    tone_enum=ToneEnum.CASUAL,
    target_audience=['运动爱好者'],
    words_to_avoid=['便宜'],
    language=ChatGptLanguageEnum.CHINESE
)
```

### 生成帖子提示词

```python
prompt = generator.generate_posts_prompt(
    product_title='SoundPro 运动蓝牙耳机 降噪 IPX7防水 30小时续航',
    bullet_points=[
        'IPX7防水设计: 无论大雨倾盆还是汗如雨下，IPX7级防水让你畅快运动',
        '30小时超长续航: 一次充电支持30小时连续播放',
        '主动降噪技术: 智能降噪芯片阻隔环境噪音',
        '舒适佩戴体验: 人体工学设计，长时间佩戴不压耳',
        '稳定蓝牙连接: 蓝牙5.3技术，连接稳定无延迟'
    ]
)
```

## 枚举类型说明

### ToneEnum - 语气风格

```python
class ToneEnum(Enum):
    FORMAL = "formal"              # 正式
    CASUAL = "casual"              # 随意
    FRIENDLY = "friendly"          # 友好
    PROFESSIONAL = "professional"  # 专业
    ENTHUSIASTIC = "enthusiastic"  # 热情
```

### ChatGptLanguageEnum - 支持的语言

```python
class ChatGptLanguageEnum(Enum):
    ENGLISH = "English"
    CHINESE = "Chinese"
    SPANISH = "Spanish"
    GERMAN = "German"
    FRENCH = "French"
    JAPANESE = "Japanese"
    KOREAN = "Korean"
    ITALIAN = "Italian"
    PORTUGUESE = "Portuguese"
```

### BrandPositionEnum - 品牌名称位置

```python
class BrandPositionEnum(Enum):
    START = "start"    # 开头
    END = "end"        # 结尾
    MIDDLE = "middle"  # 中间
```

## ChatGPT返回格式

### 标题和描述

```json
{
    "value": "生成的内容文本"
}
```

### 要点

```json
[
    {
        "feature": "特性名称",
        "description": "特性描述"
    },
    ...
]
```

### 帖子

```json
[
    {
        "post": "帖子标题",
        "description": "帖子内容"
    },
    ...
]
```

## 字符限制

| 内容类型 | 字符范围 |
|---------|---------|
| 标题 | 180-200 |
| 描述 | 1500-2000 |
| 要点 | 190-250（每个） |
| 帖子 | 100-290（每个） |

## 运行示例代码

```bash
cd /home/junfeng/Documents/work/agent
python -m prompts.example_usage
```

## 与ChatGPT API集成示例

```python
from prompts import PromptGenerator, ToneEnum, ChatGptLanguageEnum
import openai  # 或使用你的LLM客户端

# 创建生成器
generator = PromptGenerator()

# 生成提示词
prompt = generator.generate_title_prompt(
    characteristics=['防水', '长续航'],
    keywords=['蓝牙耳机', '运动'],
    language=ChatGptLanguageEnum.CHINESE
)

# 调用ChatGPT API
response = openai.ChatCompletion.create(
    model="gpt-4",
    messages=[
        {"role": "user", "content": prompt}
    ],
    temperature=0.7
)

# 解析响应
import json
result = json.loads(response.choices[0].message.content)
title = result['value']
print(f"生成的标题: {title}")
```

## 注意事项

1. **必填参数**：`characteristics` 和 `keywords` 必须是非空数组
2. **关键词顺序**：关键词的顺序很重要，会影响SEO和搜索排名
3. **字符限制**：生成的内容会严格遵守Amazon的字符限制政策
4. **品牌位置**：只有提供了 `brand_name` 时，`brand_position` 才会生效
5. **语言一致性**：确保产品信息和语言设置匹配

## 最佳实践

### 1. 关键词策略
- 将最重要的关键词放在前面
- 主关键词和可选关键词不要重复
- 使用具体、相关的关键词

### 2. 产品特征
- 列出产品最显著的3-5个特征
- 使用具体的数据和参数（如"30小时续航"而非"长续航"）
- 突出与竞品的差异化特征

### 3. 目标受众
- 明确定义目标用户群体
- 针对不同受众调整语气和内容
- 考虑用户的使用场景

### 4. 语气选择
- **FORMAL**：高端产品、专业设备
- **CASUAL**：日常消费品、年轻用户
- **PROFESSIONAL**：B2B产品、技术产品
- **FRIENDLY**：家庭用品、儿童产品
- **ENTHUSIASTIC**：新品发布、促销活动

## 技术细节

### 提示词工程原则

1. **角色设定**：让AI扮演"Amazon卖家"角色
2. **结构化要求**：使用编号列表明确要求
3. **约束条件**：明确字符限制和格式要求
4. **政策遵守**：嵌入完整的Amazon平台政策
5. **输出格式**：要求JSON格式便于程序解析

### 与PHP版本的对应关系

| PHP | Python |
|-----|--------|
| `generateTitlePrompt()` | `generate_title_prompt()` |
| `generateDescriptionPrompt()` | `generate_description_prompt()` |
| `generateBulletPointsPrompt()` | `generate_bullet_points_prompt()` |
| `generatePostsPrompt()` | `generate_posts_prompt()` |
| `ToneEnum::FORMAL` | `ToneEnum.FORMAL` |
| `$this->TITLE_CHARACTERS_LIMIT` | `self.TITLE_CHARACTERS_LIMIT` |

## License

本代码转换自PHP版本，保持原有功能和逻辑。

## 贡献

欢迎提交Issue和Pull Request！










