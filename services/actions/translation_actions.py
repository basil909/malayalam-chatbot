from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet
import logging
from services.translator_service import TranslatorService

logger = logging.getLogger(__name__)

class ActionTranslate(Action):
    def __init__(self):
        self.translator_service = TranslatorService()

    def name(self) -> Text:
        return "action_translate"

    async def run(
        self, dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:
        
        try:
            current_language = tracker.get_slot("preferred_language") or "english"
            message = tracker.latest_message.get('text', '')
            
            # Clean and extract text to translate
            text_to_translate = self.translator_service.clean_text(message)
            
            if not text_to_translate:
                if current_language == "malayalam":
                    dispatcher.utter_message(text="എന്താണ് വിവർത്തനം ചെയ്യേണ്ടത്?")
                else:
                    dispatcher.utter_message(text="What would you like to translate?")
                return []

            # Perform translation
            target_lang = 'ml' if current_language == 'english' else 'en'
            source_lang = 'en' if current_language == 'english' else 'ml'
            
            translation = await self.translator_service.translate(
                text_to_translate,
                source_lang,
                target_lang
            )

            # Format and send response
            response = self.translator_service.format_response(
                text_to_translate,
                translation,
                current_language
            )
            
            dispatcher.utter_message(text=response)
            return [SlotSet("translation", response)]

        except Exception as e:
            logger.error(f"Translation error: {str(e)}")
            error_message = self.translator_service.get_error_message(current_language)
            dispatcher.utter_message(text=error_message)
            return []