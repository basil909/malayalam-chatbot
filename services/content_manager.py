"""
Content Manager for VAKYAM AI
Handles loading and managing lesson content, quizzes, and examples
"""
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

class ContentManager:
    """Manages all educational content for the Malayalam learning bot"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self._lesson_content = {}
        self._quiz_questions = {}
        self._cultural_info = {}
        self._examples = {}
        self._load_all_content()
    
    def _load_all_content(self):
        """Load all content files"""
        try:
            self._load_lesson_content()
            self._load_quiz_questions()
            self._load_cultural_info()
            self._load_examples()
            logger.info("All content loaded successfully")
        except Exception as e:
            logger.error(f"Error loading content: {e}")
    
    def _load_lesson_content(self):
        """Load lesson content from JSON file"""
        try:
            content_file = self.data_dir / "lesson_content.json"
            if content_file.exists():
                with open(content_file, 'r', encoding='utf-8') as f:
                    self._lesson_content = json.load(f)
                logger.info(f"Loaded {len(self._lesson_content)} lesson categories")
            else:
                logger.warning(f"Lesson content file not found: {content_file}")
                self._lesson_content = self._get_default_lesson_content()
        except Exception as e:
            logger.error(f"Error loading lesson content: {e}")
            self._lesson_content = self._get_default_lesson_content()
    
    def _load_quiz_questions(self):
        """Load quiz questions from JSON file"""
        try:
            quiz_file = self.data_dir / "quiz_questions.json"
            if quiz_file.exists():
                with open(quiz_file, 'r', encoding='utf-8') as f:
                    self._quiz_questions = json.load(f)
                logger.info(f"Loaded quiz questions for {len(self._quiz_questions)} categories")
            else:
                logger.warning(f"Quiz questions file not found: {quiz_file}")
                self._quiz_questions = self._get_default_quiz_questions()
        except Exception as e:
            logger.error(f"Error loading quiz questions: {e}")
            self._quiz_questions = self._get_default_quiz_questions()
    
    def _load_cultural_info(self):
        """Load cultural information"""
        try:
            cultural_file = self.data_dir / "cultural_info.json"
            if cultural_file.exists():
                with open(cultural_file, 'r', encoding='utf-8') as f:
                    self._cultural_info = json.load(f)
            else:
                self._cultural_info = self._get_default_cultural_info()
        except Exception as e:
            logger.error(f"Error loading cultural info: {e}")
            self._cultural_info = self._get_default_cultural_info()
    
    def _load_examples(self):
        """Load example phrases and sentences"""
        try:
            examples_file = self.data_dir / "examples.json"
            if examples_file.exists():
                with open(examples_file, 'r', encoding='utf-8') as f:
                    self._examples = json.load(f)
            else:
                self._examples = self._get_default_examples()
        except Exception as e:
            logger.error(f"Error loading examples: {e}")
            self._examples = self._get_default_examples()
    
    def get_lesson_content(self, category: str, language: str = "english") -> Optional[Dict[str, Any]]:
        """Get lesson content for a specific category and language"""
        return self._lesson_content.get(category, {}).get(language)
    
    def get_quiz_questions(self, category: str, difficulty: str = None) -> List[Dict[str, Any]]:
        """Get quiz questions for a category, optionally filtered by difficulty"""
        questions = self._quiz_questions.get(category, [])
        if difficulty:
            questions = [q for q in questions if q.get("difficulty") == difficulty]
        return questions
    
    def get_cultural_info(self, topic: str, language: str = "english") -> Optional[str]:
        """Get cultural information about a specific topic"""
        return self._cultural_info.get(topic, {}).get(language)
    
    def get_examples(self, category: str, language: str = "english") -> List[Dict[str, Any]]:
        """Get example phrases for a category"""
        return self._examples.get(category, {}).get(language, [])
    
    def get_available_categories(self) -> List[str]:
        """Get list of available lesson categories"""
        return list(self._lesson_content.keys())
    
    def get_random_quiz_question(self, category: str = None) -> Optional[Dict[str, Any]]:
        """Get a random quiz question, optionally from a specific category"""
        import random
        
        if category and category in self._quiz_questions:
            questions = self._quiz_questions[category]
        else:
            # Get questions from all categories
            questions = []
            for cat_questions in self._quiz_questions.values():
                questions.extend(cat_questions)
        
        return random.choice(questions) if questions else None
    
    def _get_default_lesson_content(self) -> Dict[str, Any]:
        """Fallback lesson content if file loading fails"""
        return {
            "greetings": {
                "english": {
                    "title": "Malayalam Greetings",
                    "phrases": [
                        {
                            "english": "Hello",
                            "malayalam": "നമസ്കാരം",
                            "pronunciation": "nuh-muh-skah-rahm",
                            "usage": "General greeting"
                        }
                    ],
                    "cultural_note": "Greetings are important in Malayalam culture.",
                    "practice_tips": ["Practice daily", "Use with native speakers"]
                }
            }
        }
    
    def _get_default_quiz_questions(self) -> Dict[str, List[Dict[str, Any]]]:
        """Fallback quiz questions if file loading fails"""
        return {
            "greetings": [
                {
                    "question": "How do you say 'Hello' in Malayalam?",
                    "options": ["നമസ്കാരം", "സുപ്രഭാതം", "വിട", "നന്ദി"],
                    "correct_answer": "നമസ്കാരം",
                    "explanation": "നമസ്കാരം is the common way to say hello.",
                    "difficulty": "easy"
                }
            ]
        }
    
    def _get_default_cultural_info(self) -> Dict[str, Dict[str, str]]:
        """Fallback cultural information"""
        return {
            "kerala": {
                "english": "Kerala is known as 'God's Own Country' with rich cultural heritage.",
                "malayalam": "കേരളം 'ദൈവത്തിന്റെ സ്വന്തം നാട്' എന്നറിയപ്പെടുന്നു."
            }
        }
    
    def _get_default_examples(self) -> Dict[str, Dict[str, List[Dict[str, Any]]]]:
        """Fallback examples"""
        return {
            "daily": {
                "english": [
                    {
                        "english": "Good morning",
                        "malayalam": "സുപ്രഭാതം",
                        "pronunciation": "soo-pruh-bhaa-tham",
                        "context": "Morning greeting"
                    }
                ]
            }
        }

# Global content manager instance
content_manager = ContentManager()