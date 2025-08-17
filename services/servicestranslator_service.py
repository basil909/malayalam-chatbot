from googletrans import Translator
from typing import Optional, Dict
import logging
import asyncio
from ratelimit import limits, sleep_and_retry
import re

logger = logging.getLogger(__name__)

ONE_MINUTE = 60
MAX_REQUESTS_PER_MINUTE = 100

class TranslatorService:
    def __init__(self):
        self.translator = Translator()
        self.retry_count = 3
        self.retry_delay = 1
        # Cache for storing translations
        self.translation_cache: Dict[str, Dict[str, str]] = {}
        
        # Basic translations fallback
        self.basic_translations = {
            "cat": {"english": "cat", "malayalam": "പൂച്ച"},
            "dog": {"english": "dog", "malayalam": "നായ"},
            "hello": {"english": "hello", "malayalam": "നമസ്കാരം"},
            "thank you": {"english": "thank you", "malayalam": "നന്ദി"},
            "good morning": {"english": "good morning", "malayalam": "സുപ്രഭാതം"},
            "house": {"english": "house", "malayalam": "വീട്"},
            "water": {"english": "water", "malayalam": "വെള്ളം"},
            "food": {"english": "food", "malayalam": "ഭക്ഷണം"},
            "book": {"english": "book", "malayalam": "പുസ്തകം"},
            "tree": {"english": "tree", "malayalam": "മരം"},
            "coffee": {"english": "coffee", "malayalam": "കാപ്പി"},
            "tea": {"english": "tea", "malayalam": "ചായ"}
        }

    @sleep_and_retry
    @limits(calls=MAX_REQUESTS_PER_MINUTE, period=ONE_MINUTE)
    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """
        Translate text using Google Translate with fallback to basic translations
        """
        # Check cache first
        cache_key = f"{text}:{source_lang}:{target_lang}"
        if cache_key in self.translation_cache:
            logger.info(f"Translation found in cache: {cache_key}")
            return self.translation_cache[cache_key]

        # Handle "I will buy some X" pattern
        m = re.match(r"i will buy some (\w+)", text.lower().strip())
        if m and target_lang == "ml":
            item = m.group(1)
            if item in self.basic_translations:
                ml_item = self.basic_translations[item]["malayalam"]
                translation = f"ഞാൻ കുറച്ച് {ml_item} വാങ്ങും"
                self.translation_cache[cache_key] = translation
                return translation

        # Check basic translations
        if text.lower() in self.basic_translations:
            if target_lang == "ml":
                return self.basic_translations[text.lower()]["malayalam"]
            else:
                return self.basic_translations[text.lower()]["english"]

        # Try Google Translate
        for attempt in range(self.retry_count):
            try:
                translation = self.translator.translate(
                    text,
                    src='en' if target_lang == 'ml' else 'ml',
                    dest='ml' if target_lang == 'ml' else 'en'
                )
                # Cache the result
                self.translation_cache[cache_key] = translation.text
                return translation.text
            except Exception as e:
                logger.error(f"Translation attempt {attempt + 1} failed: {str(e)}")
                if attempt == self.retry_count - 1:
                    raise e
                await asyncio.sleep(self.retry_delay)

    def format_response(self, original: str, translation: str, language: str) -> str:
        """Format the translation response"""
        if language == "malayalam":
            return f"'{original}' എന്ന വാക്കിന്റെ മലയാളം: {translation}"
        else:
            return f"'{original}' in English: {translation}"

    def get_error_message(self, language: str) -> str:
        """Get error message based on language"""
        if language == "malayalam":
            return "വിവർത്തനത്തിൽ എന്തോ പിശക് സംഭവിച്ചു. വീണ്ടും ശ്രമിക്കാമോ?"
        return "There was an error with the translation. Please try again."

    def clean_text(self, text: str) -> str:
        """Clean and prepare text for translation"""
        remove_phrases = [
            'translate', 'into malayalam', 'to malayalam', 
            'in malayalam', 'to english', 'in english'
        ]
        cleaned_text = text.lower()
        for phrase in remove_phrases:
            cleaned_text = cleaned_text.replace(phrase, '')
        return cleaned_text.strip()