"""
Enums for ChatGPT prompt generation
"""
from enum import Enum


class ToneEnum(Enum):
    """Tone of voice for generated content"""
    FORMAL = "formal"
    CASUAL = "casual"
    FRIENDLY = "friendly"
    PROFESSIONAL = "professional"
    ENTHUSIASTIC = "enthusiastic"


class ChatGptLanguageEnum(Enum):
    """Supported languages for content generation"""
    ENGLISH = "English"
    CHINESE = "Chinese"
    SPANISH = "Spanish"
    GERMAN = "German"
    FRENCH = "French"
    JAPANESE = "Japanese"
    KOREAN = "Korean"
    ITALIAN = "Italian"
    PORTUGUESE = "Portuguese"


class BrandPositionEnum(Enum):
    """Position of brand name in title"""
    START = "start"
    END = "end"
    MIDDLE = "middle"










