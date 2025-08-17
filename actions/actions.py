import os
import sys
from pathlib import Path

# Set up cache directories dynamically
def setup_cache_dirs():
    """Setup cache directories based on environment or create in project directory"""
    # Try to get from environment variables first
    hf_home = os.environ.get('HF_HOME')
    if not hf_home:
        # Create cache directory in project root
        project_root = Path(__file__).parent.parent
        cache_dir = project_root / '.cache' / 'huggingface'
        cache_dir.mkdir(parents=True, exist_ok=True)
        hf_home = str(cache_dir)
    
    os.environ["HF_HOME"] = hf_home
    os.environ["TRANSFORMERS_CACHE"] = hf_home
    return hf_home

# Setup cache directories
CACHE_DIR = setup_cache_dirs()

from typing import Any, Text, Dict, List
from datetime import datetime
import logging
import torch
import regex as re
from transformers import AutoConfig, AutoTokenizer, AutoModelForSeq2SeqLM, AutoModelForCausalLM
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet
from functools import lru_cache
import random
from googletrans import Translator as GoogleTranslator
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate
import requests

# Import content manager
try:
    from services.content_manager import content_manager
except ImportError:
    logger.warning("ContentManager not available, using fallback content")
    content_manager = None

# Initialize logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ======================
# TRANSLATION COMPONENT
# ======================
class TranslationService:
    """
    A wrapper around HuggingFace opus-mt models to
    translate between English and Malayalam.
    """

    MODEL_MAP = {
        ("en", "ml"): "Helsinki-NLP/opus-mt-en-ml",
        ("ml", "en"): "Helsinki-NLP/opus-mt-ml-en",
    }
    SUPPORTED_LANGS = {"english": "en", "malayalam": "ml"}

    def __init__(self, cache_dir: str = None, device: str = None):
        # Use HF_HOME only (TRANSFORMERS_CACHE is deprecated)
        if cache_dir:
            os.environ["HF_HOME"] = cache_dir

        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizers = {}
        self.models = {}
        self._load_models()

    def _load_models(self):
        for (src, tgt), model_name in self.MODEL_MAP.items():
            try:
                logger.info(f"Loading {src}→{tgt} model `{model_name}` on {self.device}")
                tok = AutoTokenizer.from_pretrained(model_name)
                model = AutoModelForSeq2SeqLM.from_pretrained(model_name).to(self.device)
                self.tokenizers[(src, tgt)] = tok
                self.models[(src, tgt)] = model
            except Exception as e:
                logger.error(f"Failed to load {model_name}: {e}")
                self.tokenizers[(src, tgt)] = None
                self.models[(src, tgt)] = None

    @lru_cache(maxsize=512)
    def translate(self, text: str, target_language: str, *, explicit_request: bool = False) -> str:
        # Validate and convert target language to code
        raw_tgt = target_language.lower()
        if raw_tgt not in self.SUPPORTED_LANGS:
            raise ValueError(f"Unsupported target language: {raw_tgt}")
        tgt_code = self.SUPPORTED_LANGS[raw_tgt]   # 'en' or 'ml'

        if not text.strip():
            raise ValueError("No text provided for translation")

        # ALWAYS use the opposite direction of tgt_code
        src = "ml" if tgt_code == "en" else "en"

        # Check if we're trying to translate romanized Malayalam
        # Only block if it's not an explicit request
        if src == "ml" and all(ord(c) < 128 for c in text.strip()) and not explicit_request:
            raise ValueError(
                "Could you please type that in Malayalam script so I can translate it to English?"
            )

        tok = self.tokenizers.get((src, tgt_code))
        model = self.models.get((src, tgt_code))
        if not tok or not model:
            return {
                "ml": "ക്ഷമിക്കണം, തർജ്ജമ സേവനം ലഭ്യമല്ല.",
                "en": "Sorry, translation service is not available."
            }[tgt_code]

        # Tokenize & generate
        inputs = tok(text.strip(), return_tensors="pt", truncation=True, padding=True, max_length=512)
        ids = model.generate(**inputs.to(self.device))
        return tok.decode(ids[0], skip_special_tokens=True)

    REQUEST_PATTERNS = [
        # "translate X to Y"
        re.compile(r"(?i)^\s*translate\s+(.+?)\s+(?:to|into)\s+(english|malayalam)\s*$"),
        # "how to say X in Y"
        re.compile(r"(?i)^\s*how\s+to\s+say\s+(.+?)\s+in\s+(english|malayalam)\s*$"),
        # "what is X in Y"
        re.compile(r"(?i)^\s*what\s+is\s+(.+?)\s+in\s+(english|malayalam)\s*$"),
        # "meaning of X in Y"
        re.compile(r"(?i)^\s*meaning\s+of\s+(.+?)\s+in\s+(english|malayalam)\s*$"),
        # "translate X into Y"
        re.compile(r"(?i)^\s*translate\s+(.+?)\s+into\s+(english|malayalam)\s*$"),
        # "X in Y"
        re.compile(r"(?i)^\s*(.+?)\s+in\s+(english|malayalam)\s*$"),
        # "translate X to Y"
        re.compile(r"(?i)^\s*translate\s+(.+?)\s+to\s+(english|malayalam)\s*$"),
    ]

    def parse_request(self, user_text: str, default_target: str = "malayalam"):
        """
        Returns (clean_text, target_lang): strips out any command wrappers.
        Raises ValueError if nothing to translate.
        """
        # First try to match with patterns
        for pattern in self.REQUEST_PATTERNS:
            m = pattern.match(user_text.strip())
            if m:
                # For patterns with two groups (phrase and target)
                if len(m.groups()) == 2:
                    phrase, tgt = m.groups()
                    return phrase.strip(), tgt.lower()
                # For patterns with one group (just the phrase)
                else:
                    phrase = m.group(1)
                    return phrase.strip(), default_target

        # If no pattern matches, try to extract target language
        tgt = default_target
        cleaned = user_text.strip()

        # Check if user explicitly mentioned a target language
        if "malayalam" in user_text.lower():
            tgt = "malayalam"
        elif "english" in user_text.lower():
            tgt = "english"

        # Remove common translation keywords
        cleaned = re.sub(
            r"(?i)\b(translate|how to say|what is|meaning of|in|to|into)\b", 
            "", 
            cleaned
        ).strip()

        # Reject if the cleaned text still looks like a command
        if cleaned.lower().startswith(("translate", "what is", "how to say", "meaning of")):
            raise ValueError("Please tell me what phrase you want to translate.")

        if not cleaned:
            raise ValueError("Could not extract any text to translate")
        return cleaned, tgt

# Initialize global translation service instance
translation_service = TranslationService()

# Initialize Google Translate API
google_translator = GoogleTranslator()

# ======================
# LANGUAGE MODEL COMPONENT  
# ======================
class ModelLoader:
    _instances = {}
    _warmup_done = False

    @classmethod
    def get_model(cls, model_id: str = "mosaicml/mpt-7b-chat"):
        if model_id not in cls._instances:
            try:
                device = "cuda" if torch.cuda.is_available() else "cpu"
                logger.info(f"Initializing {model_id} on {device}...")

                # Load model with quantization if on CPU
                load_in_8bit = device == "cpu"
                torch_dtype = torch.float16 if device == "cuda" else torch.float32
                
                model = AutoModelForCausalLM.from_pretrained(
                    model_id,
                    trust_remote_code=True,
                    load_in_8bit=load_in_8bit,
                    torch_dtype=torch_dtype,
                    device_map="auto" if device == "cuda" else "cpu",
                    low_cpu_mem_usage=True
                )
                
                tokenizer = AutoTokenizer.from_pretrained(
                    model_id,
                    trust_remote_code=True
                )
                tokenizer.pad_token = tokenizer.eos_token
                
                cls._instances[model_id] = (tokenizer, model, device)
                
                # Warm up the model
                if not cls._warmup_done:
                    cls._warmup_model(model, tokenizer, device)
                    cls._warmup_done = True
                
            except ImportError as e:
                logger.error("Required package missing. Install with: pip install bitsandbytes")
                cls._instances[model_id] = (None, None, "cpu")
            except Exception as e:
                logger.error(f"Model initialization failed: {str(e)[:200]}")
                cls._instances[model_id] = (None, None, "cpu")
        return cls._instances[model_id]

    @classmethod
    def _warmup_model(cls, model, tokenizer, device):
        """Warm up the model with a simple inference to reduce first-response latency."""
        try:
            warmup_text = "Hello, how are you?"
            inputs = tokenizer(warmup_text, return_tensors="pt").to(device)
            with torch.no_grad():
                model.generate(
                    **inputs,
                    max_new_tokens=10,
                    temperature=0.7,
                    top_p=0.9,
                    repetition_penalty=1.1,
                    pad_token_id=tokenizer.eos_token_id
                )
            logger.info("Model warmup completed successfully")
        except Exception as e:
            logger.warning(f"Model warmup failed: {str(e)[:200]}")

# ======================
# CORE ACTIONS
# ======================
class BaseChatAction:
    model_id: str = "mosaicml/mpt-7b-chat"
    _response_cache = {}

    def get_model(self):
        return ModelLoader.get_model(self.model_id)

    def generate_response(self, prompt: str) -> str:
        """Generate response using local model or fallback to simple responses"""
        try:
            # Try to use local model first
            tokenizer, model, device = self.get_model()
            
            if tokenizer and model:
                return self._generate_with_local_model(prompt, tokenizer, model, device)
            else:
                logger.warning("Local model not available, using simple fallback")
                return self._get_simple_fallback_response(prompt)
                
        except Exception as e:
            logger.error(f"Error in generate_response: {e}")
            return self._get_simple_fallback_response(prompt)

    def _generate_with_local_model(self, prompt: str, tokenizer, model, device: str) -> str:
        """Generate response using the local MPT model"""
        try:
            system_prompt = (
                "You are a helpful Malayalam learning assistant. "
                "Provide helpful, encouraging responses about Malayalam language and culture. "
                "Keep responses concise and educational."
            )
            
            # Format prompt for MPT-7B-Chat
            full_prompt = f"<|im_start|>system\n{system_prompt}<|im_end|>\n<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"
            
            # Tokenize input
            inputs = tokenizer(
                full_prompt, 
                return_tensors="pt", 
                truncation=True, 
                max_length=512
            ).to(device)
            
            # Generate response
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=150,
                    temperature=0.7,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id,
                    repetition_penalty=1.1
                )
            
            # Decode response
            response = tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract only the assistant's response
            if "<|im_start|>assistant\n" in response:
                response = response.split("<|im_start|>assistant\n")[-1]
            
            return response.strip() or self._get_simple_fallback_response(prompt)
            
        except Exception as e:
            logger.error(f"Error with local model generation: {e}")
            return self._get_simple_fallback_response(prompt)

    def _get_simple_fallback_response(self, prompt: str) -> str:
        """Simple rule-based fallback responses"""
        prompt_lower = prompt.lower()
        
        if any(word in prompt_lower for word in ['hello', 'hi', 'hey']):
            return "നമസ്കാരം! I'm here to help you learn Malayalam. What would you like to know?"
        
        elif any(word in prompt_lower for word in ['learn', 'teach', 'malayalam']):
            return "Great! Let's learn Malayalam together. Try asking about greetings, numbers, or common phrases."
        
        elif any(word in prompt_lower for word in ['translate', 'meaning']):
            return "I can help with translations! Try asking 'What is [word] in Malayalam?' or use the translation feature."
        
        elif any(word in prompt_lower for word in ['bye', 'goodbye']):
            return "വിട! Keep practicing Malayalam. See you soon!"
        
        else:
            return (
                "I'm focused on helping you learn Malayalam. "
                "Try asking about Malayalam words, phrases, or culture. "
                "What would you like to learn today?"
            )

class ActionMPTChat(BaseChatAction, Action):
    def name(self) -> Text:
        return "action_mpt_chat"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        user_message = tracker.latest_message.get("text", "")
        current_lang = tracker.get_slot("preferred_language") or "english"
        
        # Show typing indicator
        typing_event = {
            "event": "typing",
            "time": datetime.now().isoformat()
        }
        dispatcher.utter_message(json_message=typing_event)
        
        try:
            prompt = f"User: {user_message}\nAssistant:"
            logger.info(f"Prompt for MPT: {prompt}")
            
            # Generate response with timeout
            response = self.generate_response(prompt)
            
            # Remove typing indicator
            dispatcher.utter_message(json_message={"event": "typing", "time": None})
            
            # Format response based on language
            if current_lang == "malayalam":
                response = self._format_malayalam_response(response)
            
            dispatcher.utter_message(text=response)
            
        except Exception as e:
            logger.error(f"Error in MPT chat: {str(e)[:200]}")
            error_message = {
                "english": "I'm having trouble processing your request. Please try again.",
                "malayalam": "നിങ്ങളുടെ അഭ്യർത്ഥന പ്രോസസ്സ് ചെയ്യാൻ എനിക്ക് പ്രയാസമുണ്ട്. വീണ്ടും ശ്രമിക്കുക."
            }
            dispatcher.utter_message(text=error_message[current_lang])
            
        return []

    def _format_malayalam_response(self, response: str) -> str:
        """Format the response for Malayalam language."""
        # Add appropriate punctuation if missing
        if not response.endswith(("!", ".", "?", ":", ";")):
            response += "."
        
        # Ensure proper spacing around Malayalam text
        response = response.strip()
        
        return response

# ======================
# CUSTOM ACTIONS
# ======================
class ActionTranslate(Action):
    def name(self) -> Text:
        return "action_translate"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        try:
            current_lang = tracker.get_slot("preferred_language") or "english"
            raw_text = tracker.latest_message.get("text", "")
            
            logger.info(f"Raw text for translation: '{raw_text}'")
            
            # Show typing indicator
            typing_event = {
                "event": "typing",
                "time": datetime.now().isoformat()
            }
            dispatcher.utter_message(json_message=typing_event)
            
            try:
                # Check if this is a menu selection (e.g., "4" for translation)
                if raw_text.strip().isdigit() and int(raw_text.strip()) == 4:
                    dispatcher.utter_message(text="Please type what you want to translate.")
                    return []
                
                # 1) Inspect the raw text for Malayalam script
                has_ml = any("\u0D00" <= c <= "\u0D7F" for c in raw_text)
                default_target = "english" if has_ml else "malayalam"

                # 2) Parse the request
                text_to_translate, target_lang = translation_service.parse_request(
                    raw_text,
                    default_target=default_target
                )
                
                if not text_to_translate:
                    raise ValueError("I couldn't find any text to translate. Please try again with a clear text to translate.")
                    
                logger.info(f"Parsed request: text='{text_to_translate}', target='{target_lang}'")
                
                # 3) First try local translation
                local_translation = translation_service.translate(
                    text_to_translate, 
                    target_lang,
                    explicit_request=True
                )
                logger.info(f"Local translation result: '{local_translation}'")
                
                # 4) Check if local translation seems poor or if it's a "tomorrow" variant
                use_cloud = (
                    local_translation.strip().lower() == text_to_translate.strip().lower()
                    or len(local_translation) < max(4, len(text_to_translate)//2)
                    or (target_lang == "malayalam" and re.search(r"to?m+o?r+o?w", text_to_translate, re.I))
                )
                
                if use_cloud:
                    try:
                        # 5) Fall back to Google Translate
                        lang_code = translation_service.SUPPORTED_LANGS[target_lang]  # "ml" or "en"
                        cloud_translation = google_translator.translate(
                            text_to_translate, 
                            src="en",
                            dest=lang_code
                        ).text
                        translated_text = cloud_translation
                        source = "Google Translate"
                        logger.info(f"Cloud translation result: '{translated_text}'")
                    except Exception as e:
                        logger.warning(f"Cloud translation failed: {str(e)}")
                        translated_text = local_translation
                        source = "Local model (fallback)"
                else:
                    translated_text = local_translation
                    source = "Local model"
                
            except ValueError as e:
                error_msg = str(e)
                logger.error(f"Translation error: {error_msg}")
                dispatcher.utter_message(text=error_msg)
                return []
            
            # Remove typing indicator
            dispatcher.utter_message(json_message={"event": "typing", "time": None})
            
            # Format response based on target language
            if target_lang == "malayalam":
                # 1) Split Malayalam string into tokens (words + punctuation)
                tokens = re.findall(r'\w+|[^\s\w]', translated_text, re.UNICODE)
                
                # 2) Word-by-word mapping
                word_map = []
                for tok in tokens:
                    if re.match(r'\w+', tok):
                        itr = transliterate(tok, sanscript.MALAYALAM, sanscript.ITRANS)
                        word_map.append(f"{tok} → {itr}")
                    else:
                        word_map.append(tok)
                word_map = "\n".join(word_map)
                
                # 3) Fluid romanization of entire sentence
                continuous = transliterate(translated_text, sanscript.MALAYALAM, sanscript.ITRANS)
                
                # 4) Dispatch only translation and pronunciation
                dispatcher.utter_message(text=f"🔤 Translation (Malayalam):\n{translated_text}")
                dispatcher.utter_message(text=f"🗣️ Pronunciation (word-by-word):\n{word_map}")
                dispatcher.utter_message(text=f"🗣️ Romanized (continuous):\n{continuous}")
            else:
                # For non-Malayalam translations, just show the translation
                dispatcher.utter_message(text=f"🔤 Translation:\n{translated_text}")
            
            return [SlotSet("last_translation", translated_text)]
            
        except Exception as e:
            logger.error(f"Translation action error: {str(e)}")
            logger.error(f"Error type: {type(e).__name__}")
            error_msg = {
                "english": "I'm having trouble with the translation. Please try again.",
                "malayalam": "തർജ്ജമയിൽ എന്തോ പിശക് സംഭവിച്ചു. വീണ്ടും ശ്രമിക്കാമോ?"
            }
            dispatcher.utter_message(text=error_msg[current_lang])
            return []
    
    def _get_pronunciation_guide(self, malayalam_text: str) -> str:
        """Generate a clean pronunciation guide for Malayalam text using ITRANS transliteration."""
        try:
            # Convert Malayalam to ITRANS (very readable for learners)
            guide = transliterate(malayalam_text, sanscript.MALAYALAM, sanscript.ITRANS)
            
            # Split into words and format each word
            words = malayalam_text.split()
            pron_words = guide.split()
            
            # Create formatted output
            formatted_output = []
            for mal_word, pron_word in zip(words, pron_words):
                formatted_output.append(f"{mal_word} → {pron_word}")
            
            return "\n".join(formatted_output)
            
        except Exception as e:
            logger.error(f"Transliteration error: {str(e)}")
            # Fallback to a simple message if transliteration fails
            return "Pronunciation guide not available"


class ActionTeachPhrase(Action):
    def name(self) -> Text:
        return "action_teach_phrase"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        from services.content_manager import content_manager
        
        lang = tracker.get_slot("preferred_language") or "english"
        topic = tracker.get_slot("current_topic") or "greetings"
        
        # Get content from ContentManager
        content = content_manager.get_lesson_content(topic, lang)
        if not content:
            available_categories = content_manager.get_available_categories()
            error_msg = {
                "english": f"No lessons available for '{topic}'. Available topics: {', '.join(available_categories)}",
                "malayalam": f"'{topic}' ന് പാഠങ്ങൾ ലഭ്യമല്ല. ലഭ്യമായ വിഷയങ്ങൾ: {', '.join(available_categories)}"
            }
            dispatcher.utter_message(text=error_msg[lang])
            return []

        # Format response with improved structure
        response_parts = [f"📖 {content.get('title', topic.capitalize())}:"]
        
        # Add phrases
        for phrase in content.get("phrases", []):
            english = phrase.get("english", "")
            malayalam = phrase.get("malayalam", "")
            pronunciation = phrase.get("pronunciation", "")
            usage = phrase.get("usage", "")
            
            phrase_line = f"• {english} → {malayalam}"
            if pronunciation:
                phrase_line += f" ({pronunciation})"
            if usage:
                phrase_line += f"\n  Usage: {usage}"
            
            response_parts.append(phrase_line)
        
        # Add cultural note
        if content.get("cultural_note"):
            response_parts.append(f"\n💡 Cultural Note: {content['cultural_note']}")
        
        # Add practice tips
        if content.get("practice_tips"):
            response_parts.append("\n🎯 Practice Tips:")
            for tip in content["practice_tips"]:
                response_parts.append(f"  • {tip}")
        
        response_parts.append("\n🔊 Try saying these phrases aloud!")
        
        dispatcher.utter_message(text="\n".join(response_parts))
        return [SlotSet("lesson_topic", topic)]

class ActionSwitchLanguage(Action):
    def name(self) -> Text:
        return "action_switch_language"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        current = tracker.get_slot("preferred_language") or "english"
        requested = next(tracker.get_latest_entity_values("language"), None)
        if not requested:
            text = tracker.latest_message.get("text", "").lower()
            if "malayalam" in text:
                requested = "malayalam"
            elif "english" in text:
                requested = "english"
            else:
                requested = "malayalam" if current == "english" else "english"
        
        confirmation = {
            "english": f"Language switched to {requested.capitalize()}",
            "malayalam": f"ഭാഷ {requested.capitalize()} ആക്കി മാറ്റി"
        }
        dispatcher.utter_message(text=confirmation[current])
        return [SlotSet("preferred_language", requested)]

# ======================
# UTILITY ACTIONS
# ======================
class ActionGetTime(Action):
    def name(self) -> Text:
        return "action_get_time"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        current_time = datetime.now().strftime("%H:%M:%S")
        lang = tracker.get_slot("preferred_language") or "english"
        
        response = {
            "english": f"Current time is {current_time}",
            "malayalam": f"നിലവിലെ സമയം {current_time} ആണ്"
        }
        dispatcher.utter_message(text=response[lang])
        return [SlotSet("current_time", current_time)]

class ActionHandleError(Action):
    def name(self) -> Text:
        return "action_handle_error"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        lang = tracker.get_slot("preferred_language") or "english"
        error_msg = {
            "english": "I didn't understand that. Could you rephrase?",
            "malayalam": "ഞാൻ അത് മനസ്സിലാക്കിയില്ല. വീണ്ടും പറയാമോ?"
        }
        dispatcher.utter_message(text=error_msg[lang])
        return []

class ActionLLMFallback(Action):
    def name(self) -> Text:
        return "action_llm_fallback"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Get the user's message
        user_message = tracker.latest_message.get("text", "")
        
        # Get the preferred language
        preferred_language = tracker.get_slot("preferred_language") or "english"
        
        # Define responses for different types of unclear questions
        unclear_responses = {
            "english": {
                "where is it": "I'm not sure what you're referring to. Could you please provide more context?",
                "lol why": "I'd be happy to explain! What specifically would you like to know more about?",
                "what do you mean": "Let me clarify that for you. What part would you like me to explain in more detail?",
                "explain that": "I'll help you understand better. What aspect would you like me to focus on?",
                "tell me more": "I'd be glad to provide more information. What would you like to know more about?",
                "I don't understand": "Let me help you understand better. What part is unclear to you?",
                "can you clarify": "Of course! What specific part would you like me to clarify?",
                "what are you talking about": "I'm here to help you learn Malayalam. What topic would you like to discuss?"
            },
            "malayalam": {
                "where is it": "എന്താണ് നിങ്ങൾ സൂചിപ്പിക്കുന്നതെന്ന് മനസ്സിലായില്ല. കൂടുതൽ വിവരങ്ങൾ തരാമോ?",
                "lol why": "വിശദീകരിക്കാൻ സന്തോഷം! എന്താണ് നിങ്ങൾക്ക് കൂടുതൽ അറിയാൻ താല്പര്യം?",
                "what do you mean": "അത് വ്യക്തമാക്കാം. ഏത് ഭാഗമാണ് കൂടുതൽ വിശദീകരിക്കേണ്ടത്?",
                "explain that": "നിങ്ങൾക്ക് മനസ്സിലാക്കാൻ സഹായിക്കാം. ഏത് വിഷയത്തെക്കുറിച്ചാണ് കൂടുതൽ വിവരങ്ങൾ വേണ്ടത്?",
                "tell me more": "കൂടുതൽ വിവരങ്ങൾ നൽകാൻ സന്തോഷം. എന്താണ് നിങ്ങൾക്ക് കൂടുതൽ അറിയാൻ താല്പര്യം?",
                "I don't understand": "നിങ്ങൾക്ക് മനസ്സിലാക്കാൻ സഹായിക്കാം. ഏത് ഭാഗമാണ് വ്യക്തമല്ലാത്തത്?",
                "can you clarify": "തീർച്ചയായും! ഏത് ഭാഗമാണ് വ്യക്തമാക്കേണ്ടത്?",
                "what are you talking about": "മലയാളം പഠിക്കാൻ ഞാൻ ഇവിടെയുണ്ട്. ഏത് വിഷയത്തെക്കുറിച്ചാണ് സംസാരിക്കാൻ താല്പര്യം?"
            }
        }

        # Check if the user's message matches any of our predefined unclear questions
        for key, response in unclear_responses[preferred_language].items():
            if key.lower() in user_message.lower():
                dispatcher.utter_message(text=response)
                return []

        # If no match found, use the LLM fallback
        try:
            # Use BaseChatAction for LLM fallback
            chat_action = BaseChatAction()
            llm_response = chat_action.generate_response(user_message)
            
            # Add Malayalam context if needed
            if preferred_language == "malayalam":
                llm_response = self._add_malayalam_context(llm_response)
            
            dispatcher.utter_message(text=llm_response)
            return []
            
        except Exception as e:
            logger.error(f"LLM fallback failed: {e}")
            # Fallback to a friendly response if LLM fails
            fallback_responses = {
                "english": "I'm here to help you learn Malayalam! Could you tell me what you'd like to know more about?",
                "malayalam": "മലയാളം പഠിക്കാൻ ഞാൻ ഇവിടെയുണ്ട്! എന്താണ് നിങ്ങൾക്ക് കൂടുതൽ അറിയാൻ താല്പര്യം?"
            }
            dispatcher.utter_message(text=fallback_responses[preferred_language])
        
        return []

    def _add_malayalam_context(self, response: str) -> str:
        """Add Malayalam context to responses when appropriate"""
        if not any(malayalam_char in response for malayalam_char in "അആഇഈഉഊഎഏഐഒഓഔകഖഗഘങചഛജഝഞടഠഡഢണതഥദധനപഫബഭമയരലവശഷസഹളഴറ"):
            # If response doesn't contain Malayalam, add a helpful note
            response += "\n\n(മലയാളത്തിൽ സഹായം വേണമെങ്കിൽ ചോദിക്കാം!)"
        return response

# ======================
# ADDITIONAL STUB ACTIONS
# ======================
class ActionChatWithFreeLLM(Action):
    def name(self) -> Text:
        return "action_chat_with_free_llm"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        dispatcher.utter_message(text="Chatting with free LLM...")
        return []

class ActionFreeTranslate(Action):
    def name(self) -> Text:
        return "action_free_translate"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        dispatcher.utter_message(text="Free translation result.")
        return [SlotSet("translation", "Translated text")]

class ActionPracticePronunciation(Action):
    def name(self) -> Text:
        return "action_practice_pronunciation"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        dispatcher.utter_message(text="Let's practice pronunciation. Repeat after me!")
        return []

class ActionCheckAnswer(Action):
    def name(self) -> Text:
        return "action_check_answer"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        dispatcher.utter_message(text="Checking your answer...")
        return []

class ActionTrackProgress(Action):
    def name(self) -> Text:
        return "action_track_progress"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        dispatcher.utter_message(text="Progress tracked.")
        return [SlotSet("current_lesson", "lesson 2")]

class ActionShowExamples(Action):
    def name(self) -> Text:
        return "action_show_examples"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Get the current lesson or topic from the tracker
        current_lesson = tracker.get_slot("current_lesson")
        
        # Define example sets for different topics
        examples = {
            "greetings": {
                "english": [
                    "Hello - നമസ്കാരം",
                    "Good morning - സുപ്രഭാതം",
                    "How are you? - സുഖമാണോ?",
                    "Good night - ശുഭ രാത്രി"
                ],
                "malayalam": [
                    "നമസ്കാരം - Hello",
                    "സുപ്രഭാതം - Good morning",
                    "സുഖമാണോ? - How are you?",
                    "ശുഭ രാത്രി - Good night"
                ]
            },
            "basic_phrases": {
                "english": [
                    "Thank you - നന്ദി",
                    "Please - ദയവായി",
                    "Sorry - ക്ഷമിക്കണം",
                    "Yes - അതെ",
                    "No - അല്ല"
                ],
                "malayalam": [
                    "നന്ദി - Thank you",
                    "ദയവായി - Please",
                    "ക്ഷമിക്കണം - Sorry",
                    "അതെ - Yes",
                    "അല്ല - No"
                ]
            }
        }

        # Get the preferred language
        preferred_language = tracker.get_slot("preferred_language") or "english"
        
        # Select appropriate examples based on the current lesson
        if current_lesson in examples:
            selected_examples = examples[current_lesson][preferred_language]
        else:
            # Default to basic phrases if no specific lesson is found
            selected_examples = examples["basic_phrases"][preferred_language]

        # Format the examples as a string
        examples_text = "\n".join(selected_examples)
        
        # Send the examples to the user
        dispatcher.utter_message(text=examples_text)
        
        return []

class LessonManager:
    """Manages lesson content and progress tracking."""
    
    lessons = {
        "1": {
            "title": "Basic Greetings",
            "words": {
                "namaskaram": "hello",
                "sukhamano": "how are you",
                "nanni": "thank you",
                "vida": "goodbye"
            },
            "examples": [
                "Namaskaram, sukhamano? (Hello, how are you?)",
                "Nanni, vida! (Thank you, goodbye!)"
            ],
            "cultural_notes": [
                "Namaskaram is a formal greeting used in Kerala",
                "It's common to ask about well-being when greeting"
            ]
        },
        "2": {
            "title": "Common Phrases",
            "words": {
                "ente": "my",
                "peru": "name",
                "evide": "where",
                "ente peru": "my name"
            },
            "examples": [
                "Ente peru John (My name is John)",
                "Evide? (Where?)"
            ],
            "cultural_notes": [
                "Names are important in Malayalam culture",
                "It's polite to use proper titles when addressing elders"
            ]
        }
    }
    
    @staticmethod
    def get_lesson(lesson_id):
        """Get lesson content by ID."""
        return LessonManager.lessons.get(lesson_id)
    
    @staticmethod
    def get_next_lesson(current_lesson):
        """Get the next lesson ID."""
        lesson_ids = sorted(LessonManager.lessons.keys())
        current_index = lesson_ids.index(current_lesson) if current_lesson in lesson_ids else -1
        return lesson_ids[current_index + 1] if current_index + 1 < len(lesson_ids) else None

class ActionLessonContent(Action):
    """Provides lesson content and tracks progress."""
    
    def name(self) -> Text:
        return "action_lesson_content"
    
    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Get current lesson or start with first lesson
        current_lesson = tracker.get_slot("current_lesson") or "1"
        lesson = LessonManager.get_lesson(current_lesson)
        
        if not lesson:
            dispatcher.utter_message(
                text="Sorry, I couldn't find that lesson. Let's start with the first lesson."
            )
            current_lesson = "1"
            lesson = LessonManager.get_lesson(current_lesson)
        
        # Format lesson content
        current_lang = tracker.get_slot("preferred_language") or "english"
        
        # Send lesson title
        if current_lang == "english":
            dispatcher.utter_message(text=f"Lesson {current_lesson}: {lesson['title']}")
        else:
            dispatcher.utter_message(text=f"പാഠം {current_lesson}: {lesson['title']}")
        
        # Send words
        if current_lang == "english":
            dispatcher.utter_message(text="Vocabulary:")
        else:
            dispatcher.utter_message(text="വാക്കുകൾ:")
        for mal, eng in lesson["words"].items():
            dispatcher.utter_message(text=f"{mal}: {eng}")
        
        # Send examples
        if current_lang == "english":
            dispatcher.utter_message(text="Examples:")
        else:
            dispatcher.utter_message(text="ഉദാഹരണങ്ങൾ:")
        for ex in lesson["examples"]:
            dispatcher.utter_message(text=ex)
        
        # Send cultural notes
        if current_lang == "english":
            dispatcher.utter_message(text="Cultural Notes:")
        else:
            dispatcher.utter_message(text="സാംസാരിക കുറിപ്പുകൾ:")
        for note in lesson["cultural_notes"]:
            dispatcher.utter_message(text=note)
        
        # Update only the current_lesson slot
        return [SlotSet("current_lesson", current_lesson)]

class ActionQuizVocabulary(Action):
    """Conducts vocabulary quizzes."""
    
    def name(self) -> Text:
        return "action_quiz_vocabulary"
    
    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        current_lesson = tracker.get_slot("current_lesson")
        lesson = LessonManager.get_lesson(current_lesson)
        
        if not lesson:
            dispatcher.utter_message(text="Please start a lesson first.")
            return []
        
        # Select a random word from the lesson
        words = list(lesson["words"].items())
        question_word, correct_answer = random.choice(words)
        
        # Generate distractors from other words in the lesson
        distractors = [eng for mal, eng in words if eng != correct_answer]
        distractors = random.sample(distractors, min(3, len(distractors)))
        
        # Combine correct answer and distractors
        options = [correct_answer] + distractors
        random.shuffle(options)
        
        # Update slots first
        slots = {
            "quiz_question": question_word,
            "quiz_correct_answer": correct_answer,
            "quiz_options": options,
            "quiz_correct": None
        }
        
        # Format the quiz message
        current_lang = tracker.get_slot("preferred_language") or "english"
        if current_lang == "english":
            message = f"What does '{question_word}' mean?\n"
        else:
            message = f"'{question_word}' എന്നതിന്റെ അർത്ഥം എന്താണ്?\n"
        
        # Add numbered options
        for i, option in enumerate(options, 1):
            message += f"{i}. {option}\n"
        
        # Send the formatted message
        dispatcher.utter_message(text=message)
        
        return [SlotSet(key, value) for key, value in slots.items()]

class ActionCheckQuizAnswer(Action):
    def name(self) -> Text:
        return "action_check_quiz_answer"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:

        # 1. Retrieve slots
        raw_answer = tracker.get_slot("quiz_answer") or ""
        correct_answer = tracker.get_slot("quiz_correct_answer") or ""
        options = tracker.get_slot("quiz_options") or []
        current_lang = tracker.get_slot("preferred_language") or "english"

        logger.info(f"[Quiz] Raw answer: {raw_answer}")
        logger.info(f"[Quiz] Correct answer: {correct_answer}")
        logger.info(f"[Quiz] Options: {options}")

        # Check if this looks like a non-quiz input
        if len(raw_answer.split()) > 3 or not options:  # If answer is a long phrase or no quiz is active
            # Trigger fallback for non-quiz inputs
            fallback = ActionLLMFallback()
            return fallback.run(dispatcher, tracker, domain)

        # 2. Map numeric reply to option text if needed
        user_answer = raw_answer.strip()
        logger.info(f"[Quiz] Initial user answer: {user_answer}")
        
        if user_answer.isdigit():
            idx = int(user_answer) - 1
            if 0 <= idx < len(options):
                mapped = options[idx]
                logger.info(f"[Quiz] Mapped numeric '{raw_answer}' → '{mapped}'")
                user_answer = mapped
            else:
                logger.warning(f"[Quiz] Invalid numeric answer: {raw_answer} (options length: {len(options)})")
                dispatcher.utter_message(text="Please select a valid option number.")
                return []

        # 3. Compare answers (case-insensitive)
        is_correct = user_answer.lower() == correct_answer.lower()
        logger.info(f"[Quiz] Answer comparison: {user_answer.lower()} == {correct_answer.lower()} -> {is_correct}")

        # 4. Update score & progress with proper cumulative scoring
        current_total_score = tracker.get_slot("total_quiz_score") or 0
        questions_attempted = tracker.get_slot("questions_attempted") or 0
        lessons_completed = tracker.get_slot("lessons_completed") or []
        
        # Update totals
        new_total_score = current_total_score + (100 if is_correct else 0)
        new_questions_attempted = questions_attempted + 1
        
        # Calculate proper average score
        new_average_score = new_total_score / new_questions_attempted if new_questions_attempted > 0 else 0
        
        if is_correct and tracker.get_slot("current_lesson") not in lessons_completed:
            lessons_completed.append(tracker.get_slot("current_lesson"))
            logger.info(f"[Quiz] Added lesson {tracker.get_slot('current_lesson')} to completed lessons")

        # 5. Send appropriate response based on language
        if current_lang == "english":
            if is_correct:
                dispatcher.utter_message(text="Correct! Well done!")
            else:
                dispatcher.utter_message(text=f"Sorry, that's not correct. The correct answer is: {correct_answer}")
        else:
            if is_correct:
                dispatcher.utter_message(text="ശരിയാണ്! നന്നായി!")
            else:
                dispatcher.utter_message(text=f"ക്ഷമിക്കണം, അത് ശരിയല്ല. ശരിയായ ഉത്തരം: {correct_answer}")

        # 6. Return updated slots with proper scoring
        return [
            SlotSet("quiz_score", new_average_score),
            SlotSet("total_quiz_score", new_total_score),
            SlotSet("questions_attempted", new_questions_attempted),
            SlotSet("lessons_completed", lessons_completed),
            SlotSet("quiz_correct", is_correct)
        ]

class ActionShowProgress(Action):
    def name(self) -> Text:
        return "action_show_progress"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        current_lang = tracker.get_slot("preferred_language") or "english"
        lessons_completed = tracker.get_slot("lessons_completed") or []
        quiz_score = tracker.get_slot("quiz_score") or 0.0
        proficiency_level = tracker.get_slot("proficiency_level") or "Beginner"
        
        # Format response based on language
        if current_lang == "english":
            response = f"You've completed {len(lessons_completed)} lessons with an average score of {quiz_score:.1f}%. "
            response += f"Your current proficiency level is {proficiency_level}."
        else:
            response = f"നിങ്ങൾ {len(lessons_completed)} പാഠങ്ങൾ പൂർത്തിയാക്കി, ശരാശരി സ്കോർ {quiz_score:.1f}% ആണ്. "
            response += f"നിങ്ങളുടെ നിലവിലെ പ്രാവീണ്യ നില {proficiency_level} ആണ്."
        
        dispatcher.utter_message(text=response)
        return []

class ActionFillBlankExercise(Action):
    def name(self) -> Text:
        return "action_fill_blank_exercise"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        # Get current lesson or default to first lesson
        current_lesson = tracker.get_slot("current_lesson") or "1"
        
        # Send introduction message
        dispatcher.utter_message(response="utter_fill_blank_intro", 
                               current_lesson=current_lesson)
        
        # Get preferred language
        preferred_language = tracker.get_slot("preferred_language") or "english"
        
        # Generate fill-in-the-blank exercise based on language
        if preferred_language == "english":
            dispatcher.utter_message(text="Example: Ente ___ John (My ___ is John). Fill in the blanks!")
        else:
            dispatcher.utter_message(text="ഉദാഹരണം: എന്റെ ___ ജോൺ (My ___ is John). ശൂന്യസ്ഥാനങ്ങൾ പൂരിപ്പിക്കൂ!")
        
        return [SlotSet("current_lesson", current_lesson)]

class ActionStartRolePlay(Action):
    def name(self) -> Text:
        return "action_start_role_play"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        # Send role-play introduction
        dispatcher.utter_message(response="utter_role_play_intro")
        
        # Set role-play state to active
        return [SlotSet("role_play_active", True)]

