"""
Generates prompts to ChatGPT for different listing parts
"""
from typing import List, Optional, Tuple

from .enums import ToneEnum, ChatGptLanguageEnum, BrandPositionEnum


class PromptGenerator:
    """Generates prompts for Amazon product listings using ChatGPT"""
    
    # Character limits for different content types
    TITLE_CHARACTERS_LIMIT: Tuple[int, int] = (180, 200)
    DESCRIPTION_CHARACTERS_LIMIT: Tuple[int, int] = (1500, 2000)
    BULLET_CHARACTERS_LIMIT: Tuple[int, int] = (190, 250)
    POST_CHARACTERS_LIMIT: Tuple[int, int] = (100, 290)

    def generate_title_prompt(
        self,
        characteristics: List[str],
        keywords: List[str],
        brand_name: Optional[str] = None,
        brand_position: Optional[BrandPositionEnum] = None,
        product_name: Optional[str] = None,
        tone_enum: ToneEnum = ToneEnum.FORMAL,
        target_audience: Optional[List[str]] = None,
        words_to_avoid: Optional[List[str]] = None,
        language: ChatGptLanguageEnum = ChatGptLanguageEnum.ENGLISH
    ) -> str:
        """
        Generate prompt for product title
        
        Args:
            characteristics: Product characteristics (required, non-empty)
            keywords: Main keywords (required, non-empty)
            brand_name: Brand name
            brand_position: Position of brand name in title
            product_name: Product name
            tone_enum: Tone of the content
            target_audience: Target audience list
            words_to_avoid: Words to avoid in output
            language: Output language
            
        Returns:
            Generated prompt string
        """
        target_audience = target_audience or []
        words_to_avoid = words_to_avoid or []
        
        length_from, length_to = self.TITLE_CHARACTERS_LIMIT
        result = f"You are an Amazon Seller, write an Amazon product listing title between {length_from}-{length_to} chars"
        
        if product_name:
            result += f" for {product_name}"
        
        result += ".\nProduct has next characteristics: " + ", ".join(characteristics)
        
        elem = 0
        result += ".\nThe listing title must have the following elements:\n"
        
        if brand_name:
            elem += 1
            result += f"{elem}. Brand: {brand_name}"
            
            if brand_position is not None:
                result += f", brand name must be at the {brand_position.value} of the title"
            
            result += "\n"
        
        elem += 1
        result += f"{elem}. Tone: {tone_enum.value}\n"
        
        elem += 1
        result += f"{elem}. Must contain main keywords (order matters): " + ", ".join(keywords)
        
        if target_audience:
            elem += 1
            result += f"\n{elem}. Target Audience: " + ", ".join(target_audience)
        
        if words_to_avoid:
            elem += 1
            result += f'\n{elem}. Avoids the use of the word "' + ",".join(words_to_avoid) + '" in the output'
        
        elem += 1
        result += f"\n{elem}. Ensure that your generated output aligns with the below Amazon's listing title policy:\n\"\"\""
        
        result += ("\n • For most product categories, titles must not exceed 200 characters, including spaces."
                   " While staying within this limit, prioritize concise, focused, and relevant titles that clearly convey key product information.")
        
        result += ("\n • Special characters such as !, $, ?, _, {, }, ^, ¬, and ¦ are not permitted unless they are part of the brand name."
                   " Avoid decorative symbols, emojis, or unnecessary punctuation to maintain professionalism and compliance."
                   " Use numbers and hyphens judiciously where appropriate (e.g., \"6-Pack\", \"Non-Stick\").")
        
        result += ("\n • Avoid using ALL CAPS. Instead, apply Title Case (e.g., \"Wireless Bluetooth Headphones for Kids\")"
                   " for a professional and visually appealing presentation."
                   " And aim for a natural, readable flow that appeals to both customers and search algorithms.")
        
        result += ("\n • Avoid including subjective or promotional phrases such as \"Hot Item\", \"buy now\", \"get it now\","
                   " \"free shipping\", \"Best Seller\" or \"100% Quality Guaranteed\"."
                   " Such terms add no meaningful value and breach Amazon title policy.")
        
        result += ("\n • Titles must not contain the same word more than twice, except for prepositions, articles"
                   " (e.g., \"the\", \"a\", \"an\"), and conjunctions (e.g., \"and\", \"or\")."
                   " This ensures titles remain clear, concise, and easy to read."
                   "  For example, \"Baby Boy Outfits Baby Boy fall Winter Clothes Baby Boy Long Sleeve Suspender Outfit Sets\""
                   " is a non-compliant title.")
        
        result += ("\n • Capitalize the first letter of each word, except for prepositions (in, on, over, with),"
                   " conjunctions (and, or, for), or articles (the, a, an).")
        
        result += '\n • Use numerals: "2" instead of "two".'
        result += '\n"""'
        
        elem += 1
        result += f"\n{elem}. Language: {language.value}"
        
        return result + '.\nWrite response as JSON object in next format: {"value": "title"}'

    def generate_description_prompt(
        self,
        characteristics: List[str],
        keywords: List[str],
        optional_keywords: Optional[List[str]] = None,
        brand_name: Optional[str] = None,
        product_name: Optional[str] = None,
        tone_enum: ToneEnum = ToneEnum.FORMAL,
        target_audience: Optional[List[str]] = None,
        words_to_avoid: Optional[List[str]] = None,
        language: ChatGptLanguageEnum = ChatGptLanguageEnum.ENGLISH
    ) -> str:
        """
        Generate prompt for product description
        
        Args:
            characteristics: Product characteristics (required, non-empty)
            keywords: Main keywords (required, non-empty)
            optional_keywords: Optional keywords to include
            brand_name: Brand name
            product_name: Product name
            tone_enum: Tone of the content
            target_audience: Target audience list
            words_to_avoid: Words to avoid in output
            language: Output language
            
        Returns:
            Generated prompt string
        """
        optional_keywords = optional_keywords or []
        target_audience = target_audience or []
        words_to_avoid = words_to_avoid or []
        
        length_from, length_to = self.DESCRIPTION_CHARACTERS_LIMIT
        
        # Remove optional keywords that are already in main keywords
        optional_keywords = [kw for kw in optional_keywords if kw not in keywords]
        
        result = "You are an Amazon Seller, create a product listing description"
        
        if product_name:
            result += f" for {product_name}"
        
        elem = 1
        
        result += (f". The listing product description must have the following elements:\n"
                  f"{elem}. Length: between {length_from} and {length_to} characters\n")
        
        if brand_name:
            elem += 1
            result += f"{elem}. Brand: {brand_name}\n"
        
        elem += 1
        result += f"{elem}. Tone: {tone_enum.value}\n"
        
        elem += 1
        result += f"{elem}. Must contain Main keywords: " + ", ".join(keywords)
        
        if optional_keywords:
            elem += 1
            result += f"\n{elem}. Include the optional single keywords: " + ", ".join(optional_keywords)
        
        elem += 1
        result += f"\n{elem}. Product characteristics: " + ", ".join(characteristics)
        
        if target_audience:
            elem += 1
            result += f"\n{elem}. Target Audience: " + ", ".join(target_audience)
        
        if words_to_avoid:
            elem += 1
            result += f'\n{elem}. Avoids the use of the word "' + ",".join(words_to_avoid) + '" in the output'
        
        elem += 1
        result += f"\n{elem}. Language: {language.value}"
        
        return (result + '\nWrite response as JSON object in next format: {"value": "description"}'
                "\nEnsure that description adheres to the specified character limits!")

    def generate_bullet_points_prompt(
        self,
        characteristics: List[str],
        keywords: List[str],
        optional_keywords: Optional[List[str]] = None,
        product_name: Optional[str] = None,
        tone_enum: ToneEnum = ToneEnum.FORMAL,
        target_audience: Optional[List[str]] = None,
        words_to_avoid: Optional[List[str]] = None,
        language: ChatGptLanguageEnum = ChatGptLanguageEnum.ENGLISH
    ) -> str:
        """
        Generate prompt for product bullet points
        
        Args:
            characteristics: Product characteristics (required, non-empty)
            keywords: Main keywords (required, non-empty)
            optional_keywords: Optional keywords to include
            product_name: Product name
            tone_enum: Tone of the content
            target_audience: Target audience list
            words_to_avoid: Words to avoid in output
            language: Output language
            
        Returns:
            Generated prompt string
        """
        optional_keywords = optional_keywords or []
        target_audience = target_audience or []
        words_to_avoid = words_to_avoid or []
        
        length_from, length_to = self.BULLET_CHARACTERS_LIMIT
        
        # Remove optional keywords that are already in main keywords
        optional_keywords = [kw for kw in optional_keywords if kw not in keywords]
        
        result = 'You are an Amazon Seller, create 5 product listing bullet points'
        
        if product_name:
            result += f" for {product_name}"
        
        result += ".\nProduct has next characteristics: " + ", ".join(characteristics)
        
        elem = 1
        result += (f"\nEach bullet point must have the following elements:\n"
                  f"{elem}. Sum of feature and description fields length must be exactly between "
                  f"{length_from} and {length_to} characters (this is important!)\n")
        
        elem += 1
        result += f"{elem}. Tone: {tone_enum.value}"
        
        if target_audience:
            elem += 1
            result += f"\n{elem}. Target Audience: " + ", ".join(target_audience)
        
        if words_to_avoid:
            elem += 1
            result += f'\n{elem}. Avoids the use of the word "' + ",".join(words_to_avoid) + '" in the output'
        
        elem += 1
        result += f"\n{elem}. Language: {language.value}"
        
        result += "\nYou must use next keywords (order matters): " + ", ".join(keywords)
        
        if optional_keywords:
            result += "\nYou may also use the optional single keywords: " + ", ".join(optional_keywords)
        
        result += ('\nWrite response as JSON array in next format: '
                  '[{"feature": "Short feature A name", "description": "Feature A description"}, ...]')
        
        return result

    def generate_posts_prompt(
        self,
        product_title: str,
        bullet_points: List[str]
    ) -> str:
        """
        Generate prompt for Amazon posts
        
        Args:
            product_title: Product title (required, non-empty)
            bullet_points: List of bullet points (required, non-empty)
            
        Returns:
            Generated prompt string
        """
        length_from, length_to = self.POST_CHARACTERS_LIMIT
        
        result = ('You are an Amazon Seller, create 5 amazon posts base on listing info and '
                 'Amazon posts policy requirement below.')
        
        elem = 1
        
        result += "\nEach amazon post must have the following elements:"
        result += (f"\n{elem}. Sum of amazon post length must be exactly between {length_from} "
                  f"and {length_to} characters (this is important!)")
        
        elem += 1
        result += f"\n{elem}. The post may contain emojis"
        
        elem += 1
        result += f"\n{elem}. The post may contain hashtags"
        
        elem += 1
        tone = ToneEnum.FRIENDLY.value
        result += f"\n{elem}. Tone: {tone}"
        
        elem += 1
        result += f"\n{elem}. Follow by Amazon Post Policy"
        
        elem += 1
        english = ChatGptLanguageEnum.ENGLISH.value
        result += f"\n{elem}. Language: {english}"
        
        result += "\nProduct Information:\n###"
        
        result += f"\nTitle: {product_title}"
        
        all_bullet_points_text = "\n".join(bullet_points)
        result += f"\nKey Features:\n{all_bullet_points_text}"
        
        result += "\n###"
        
        result += '\nAmazon Post Policy\n"""\n'
        
        result += ("Posts captions guidelines: Custom captions can help highlight your brand's unique value, describe"
                  " product benefits, or communicate a call to action. Accurate references for compatibility purposes,"
                  " such as \"Works with X\" or \"Compatible with Y\" are permitted, provided the primary product is"
                  " positioned first in the caption, featured prominently in any image, and in the case of Amazon products"
                  " these must be referred to correctly.")
        
        result += ("\nIf you use a call-to-action (CTA) in your Post caption, the CTA must be clear and precise."
                  " \"Click Here\" or other non-specific variations aren't permitted.")
        
        result += ("\nKeep it short and concise: To ensure readability, we recommend each Post should be 300 characters"
                  " or less. Captions may contain shorthand obfuscated words (such as \"H8 stains?\" or"
                  " \"now w/out sugar\"), hashtags, and emoticons.")
        
        result += ("\nTell a story: Avoid using product descriptions or customer reviews. Use captions with carefully"
                  " selected, relevant keywords to support the visual story in your Post image.")
        
        result += ("\nAvoid content repetition: Avoid repeating content that is already available on product detail"
                  " pages, such as text and images. Make the caption authentic, strategic, and intentional")
        
        result += '\n"""\n'
        
        result += ("\nDon't remove spec symbols from response and write response as JSON array in next format: "
                  '[{"post": "Post name", "description": "Post description"}, ...]')
        
        return result





