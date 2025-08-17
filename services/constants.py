"""
Constants for VAKYAM AI Malayalam Learning Bot
Centralized constants to avoid magic strings and improve maintainability
"""

# Slot Names
SLOT_PREFERRED_LANGUAGE = "preferred_language"
SLOT_QUIZ_SCORE = "quiz_score"
SLOT_TOTAL_QUIZ_SCORE = "total_quiz_score"
SLOT_QUESTIONS_ATTEMPTED = "questions_attempted"
SLOT_LESSONS_COMPLETED = "lessons_completed"
SLOT_CURRENT_LESSON = "current_lesson"
SLOT_QUIZ_ANSWER = "quiz_answer"
SLOT_QUIZ_CORRECT_ANSWER = "quiz_correct_answer"
SLOT_QUIZ_OPTIONS = "quiz_options"
SLOT_QUIZ_CORRECT = "quiz_correct"
SLOT_CURRENT_TOPIC = "current_topic"
SLOT_LESSON_TOPIC = "lesson_topic"
SLOT_PROFICIENCY_LEVEL = "proficiency_level"
SLOT_LAST_TRANSLATION = "last_translation"

# Languages
LANGUAGE_ENGLISH = "english"
LANGUAGE_MALAYALAM = "malayalam"

# Lesson Categories
CATEGORY_GREETINGS = "greetings"
CATEGORY_BASICS = "basics"
CATEGORY_NUMBERS = "numbers"
CATEGORY_FAMILY = "family"
CATEGORY_FOOD = "food"
CATEGORY_COLORS = "colors"
CATEGORY_TIME = "time"

# Quiz Difficulties
DIFFICULTY_EASY = "easy"
DIFFICULTY_MEDIUM = "medium"
DIFFICULTY_HARD = "hard"

# Proficiency Levels
PROFICIENCY_BEGINNER = "beginner"
PROFICIENCY_INTERMEDIATE = "intermediate"
PROFICIENCY_ADVANCED = "advanced"

# Score Thresholds
SCORE_THRESHOLD_INTERMEDIATE = 70.0
SCORE_THRESHOLD_ADVANCED = 85.0

# Quiz Settings
MAX_QUIZ_ANSWER_LENGTH = 3  # Maximum words in quiz answer
QUIZ_COMPLETION_THRESHOLD = 80.0  # Score needed to complete lesson

# Model Settings
DEFAULT_MODEL_ID = "mosaicml/mpt-7b-chat"
MODEL_MAX_TOKENS = 150
MODEL_TEMPERATURE = 0.7
MODEL_TOP_P = 0.9

# Translation Settings
TRANSLATION_TIMEOUT = 10
TRANSLATION_CACHE_SIZE = 512

# Response Templates
RESPONSES = {
    LANGUAGE_ENGLISH: {
        "greeting": "നമസ്കാരം! (Namaskaram!) Hello! I'm VAKYAM AI, your Malayalam learning assistant.",
        "goodbye": "വിട! (Vida!) Goodbye! Keep practicing Malayalam.",
        "quiz_correct": "Correct! Well done!",
        "quiz_incorrect": "Sorry, that's not correct. The correct answer is: {answer}",
        "lesson_completed": "Congratulations! You've completed this lesson.",
        "translation_error": "I'm having trouble with the translation. Please try again.",
        "content_not_found": "Content not available for this topic.",
        "fallback": "I'm here to help you learn Malayalam! What would you like to know?"
    },
    LANGUAGE_MALAYALAM: {
        "greeting": "നമസ്കാരം! ഞാൻ VAKYAM AI, നിങ്ങളുടെ മലയാളം പഠന സഹായി.",
        "goodbye": "വിട! മലയാളം പരിശീലിക്കുന്നത് തുടരുക.",
        "quiz_correct": "ശരിയാണ്! നന്നായി!",
        "quiz_incorrect": "ക്ഷമിക്കണം, അത് ശരിയല്ല. ശരിയായ ഉത്തരം: {answer}",
        "lesson_completed": "അഭിനന്ദനങ്ങൾ! നിങ്ങൾ ഈ പാഠം പൂർത്തിയാക്കി.",
        "translation_error": "തർജ്ജമയിൽ എന്തോ പിശക് സംഭവിച്ചു. വീണ്ടും ശ്രമിക്കാമോ?",
        "content_not_found": "ഈ വിഷയത്തിന് ഉള്ളടക്കം ലഭ്യമല്ല.",
        "fallback": "മലയാളം പഠിക്കാൻ ഞാൻ ഇവിടെയുണ്ട്! എന്താണ് അറിയാൻ താല്പര്യം?"
    }
}

# Cultural Topics
CULTURAL_TOPICS = [
    "kerala",
    "festivals", 
    "cuisine",
    "art",
    "history",
    "traditions",
    "music",
    "dance"
]

# File Paths
DATA_DIR = "data"
LESSON_CONTENT_FILE = "lesson_content.json"
QUIZ_QUESTIONS_FILE = "quiz_questions.json"
CULTURAL_INFO_FILE = "cultural_info.json"
EXAMPLES_FILE = "examples.json"