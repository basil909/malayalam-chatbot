from flask import Flask, render_template, request, jsonify
from markupsafe import escape
import requests
import logging
import os
from functools import wraps
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

app = Flask(__name__)

# Security configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
app.config['DEBUG'] = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'

# Configure logging
log_level = os.environ.get('LOG_LEVEL', 'INFO').upper()
logging.basicConfig(
    level=getattr(logging, log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Rasa server URLs with environment variable support
RASA_API_URL = os.environ.get('RASA_API_URL', 'http://localhost:5005')
RASA_WEBHOOK_URL = f"{RASA_API_URL}/webhooks/rest/webhook"

# Configure requests session with retry strategy
session = requests.Session()
retry_strategy = Retry(
    total=3,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["HEAD", "GET", "POST"],
    backoff_factor=1
)
adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("http://", adapter)
session.mount("https://", adapter)

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    try:
        # Check Rasa connection
        rasa_status = "unknown"
        try:
            response = session.get(f"{RASA_API_URL}/status", timeout=5)
            rasa_status = "healthy" if response.status_code == 200 else "unhealthy"
        except Exception:
            rasa_status = "unreachable"
        
        health_data = {
            "status": "healthy",
            "timestamp": int(time.time()),
            "services": {
                "flask": "healthy",
                "rasa": rasa_status
            },
            "version": "1.0.0"
        }
        
        status_code = 200 if rasa_status == "healthy" else 503
        return jsonify(health_data), status_code
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            "status": "unhealthy",
            "error": str(e),
            "timestamp": int(time.time())
        }), 500

@app.route('/')
def entry():
    """Main entry page"""
    try:
        return render_template('entry.html')
    except Exception as e:
        logger.error(f"Error rendering entry page: {e}")
        return "Service temporarily unavailable", 503

@app.route('/chat')
def chat():
    """Chat interface page"""
    try:
        return render_template('chat.html')
    except Exception as e:
        logger.error(f"Error rendering chat page: {e}")
        return "Service temporarily unavailable", 503

def validate_input(f):
    """Decorator to validate and sanitize input"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if request.method == 'POST':
            if not request.json:
                return jsonify({"error": "Invalid JSON"}), 400
            
            message = request.json.get('message', '').strip()
            if not message:
                return jsonify({"error": "Message cannot be empty"}), 400
            
            # Sanitize message length
            if len(message) > 1000:
                return jsonify({"error": "Message too long"}), 400
            
            # Store sanitized message
            request.json['message'] = escape(message)
        
        return f(*args, **kwargs)
    return decorated_function

@app.route('/send_message', methods=['POST'])
@validate_input
def chat_endpoint():
    user_message = request.json.get('message')
    sender_id = request.json.get('sender', 'anonymous_user')
    
    logger.info(f"Received message from {sender_id}: {user_message[:100]}...")
    
    current_time = time.time()
    
    # Enhanced Malayalam learning responses with better AI
    def get_smart_response(message):
        message_lower = message.lower()
        
        # Enhanced greetings with time-based responses
        if any(word in message_lower for word in ['hello', 'hi', 'hey', 'namaste', 'namaskaram']):
            import datetime
            hour = datetime.datetime.now().hour
            if 5 <= hour < 12:
                return """🌅 സുപ്രഭാതം! (Suprabhatham!) Good morning!

I'm VAKYAM AI, your Malayalam learning companion. Ready to start your Malayalam journey today?

**Quick Start Options:**
• Type "teach me" for lessons
• Type "translate [word]" for translations  
• Type "quiz" for practice
• Type "culture" for Kerala insights"""
            elif 12 <= hour < 17:
                return """☀️ ശുഭ ഉച്ചകഴിഞ്ഞ്! (Shubha Uchakazhinja!) Good afternoon!

I'm VAKYAM AI! What would you like to learn about Malayalam today?"""
            else:
                return """🌙 ശുഭ സന്ധ്യ! (Shubha Sandhya!) Good evening!

I'm VAKYAM AI, ready to help you with Malayalam learning!"""
        
        # Enhanced learning with specific topics
        elif any(word in message_lower for word in ['learn', 'teach', 'malayalam', 'lesson']):
            topics = ['greetings', 'numbers', 'family', 'food', 'colors', 'animals']
            if any(topic in message_lower for topic in topics):
                if 'greetings' in message_lower or 'greeting' in message_lower:
                    return """🙏 **Malayalam Greetings Lesson**

**Basic Greetings:**
• നമസ്കാരം (Namaskaram) - Hello/Goodbye [nah-mas-kah-ram]
• സുപ്രഭാതം (Suprabhatham) - Good morning [su-pra-bha-tham]
• ശുഭരാത്രി (Shubharathri) - Good night [shu-bha-ra-thri]

**Asking How Someone Is:**
• എങ്ങനെയുണ്ട്? (Enganeund?) - How are you? [en-ga-ne-und]
• സുഖമാണോ? (Sukhamano?) - Are you well? [su-kha-ma-no]

**Responses:**
• നല്ലതാണ് (Nallathaanu) - I'm fine [nal-la-tha-nu]
• സുഖമാണ് (Sukhamanu) - I'm well [su-kha-ma-nu]

Try saying: "How do you say good morning?" for more!"""
                
                elif 'numbers' in message_lower or 'number' in message_lower:
                    return """🔢 **Malayalam Numbers Lesson**

**Basic Numbers (1-10):**
• ഒന്ന് (Onnu) - One [on-nu]
• രണ്ട് (Randu) - Two [ran-du]  
• മൂന്ന് (Moonnu) - Three [moon-nu]
• നാല് (Naalu) - Four [naa-lu]
• അഞ്ച് (Anchu) - Five [an-chu]
• ആറ് (Aaru) - Six [aa-ru]
• ഏഴ് (Ezhu) - Seven [e-zhu]
• എട്ട് (Ettu) - Eight [et-tu]
• ഒമ്പത് (Ombathu) - Nine [om-ba-thu]
• പത്ത് (Pathu) - Ten [pa-thu]

Try asking: "How do you count to 20?" for more numbers!"""
                
                elif 'family' in message_lower:
                    return """👨‍👩‍👧‍👦 **Malayalam Family Terms**

**Immediate Family:**
• അച്ഛന് (Achan) - Father [a-chan]
• അമ്മ (Amma) - Mother [am-ma]
• മകൻ (Makan) - Son [ma-kan]
• മകൾ (Makal) - Daughter [ma-kal]
• സഹോദരൻ (Sahodaran) - Brother [sa-ho-da-ran]
• സഹോദരി (Sahodari) - Sister [sa-ho-da-ri]

**Extended Family:**
• മുത്തച്ഛൻ (Muthachan) - Grandfather [mu-tha-chan]
• മുത്തശ്ശി (Muthashi) - Grandmother [mu-tha-shi]
• മാമൻ (Maaman) - Uncle [maa-man]
• മാമി (Maami) - Aunt [maa-mi]

Try: "How do you say cousin?" for more family terms!"""
            
            else:
                return """📚 **Malayalam Learning Topics**

Choose what you'd like to learn:

🙏 **Greetings** - Basic hello, goodbye, how are you
🔢 **Numbers** - Counting from 1-100  
👨‍👩‍👧‍👦 **Family** - Family member names
🍛 **Food** - Common food items and cooking terms
🌈 **Colors** - All the colors in Malayalam
🐘 **Animals** - Animals you'll see in Kerala
🏠 **Home** - House parts and furniture
⏰ **Time** - Days, months, telling time

Just say: "Teach me [topic]" - for example: "Teach me colors"!"""
        
        # Enhanced translation with actual translation attempts
        elif any(word in message_lower for word in ['translate', 'meaning', 'what is', 'how do you say']):
            # Extract the word to translate
            import re
            
            # Common translation patterns
            patterns = [
                r'translate\s+(.+?)(?:\s+to\s+malayalam)?$',
                r'what\s+is\s+(.+?)\s+in\s+malayalam',
                r'how\s+do\s+you\s+say\s+(.+?)(?:\s+in\s+malayalam)?$',
                r'meaning\s+of\s+(.+?)(?:\s+in\s+malayalam)?$'
            ]
            
            word_to_translate = None
            for pattern in patterns:
                match = re.search(pattern, message_lower)
                if match:
                    word_to_translate = match.group(1).strip()
                    break
            
            # Simple translation dictionary
            translations = {
                'water': 'വെള്ളം (Vellam)',
                'food': 'ഭക്ഷണം (Bhakshanam)', 
                'house': 'വീട് (Veedu)',
                'good': 'നല്ലത് (Nallathu)',
                'bad': 'മോശം (Mosham)',
                'big': 'വലിയ (Valiya)',
                'small': 'ചെറിയ (Cheriya)',
                'love': 'സ്നേഹം (Sneham)',
                'friend': 'സുഹൃത്ത് (Suhruthu)',
                'book': 'പുസ്തകം (Pusthakam)',
                'school': 'സ്കൂൾ (School)',
                'work': 'ജോലി (Joli)',
                'money': 'പണം (Panam)',
                'time': 'സമയം (Samayam)',
                'beautiful': 'സുന്ദരം (Sundaram)',
                'happy': 'സന്തോഷം (Santhosham)',
                'sad': 'ദുഃഖം (Duhkham)',
                'yes': 'അതെ (Athe)',
                'no': 'ഇല്ല (Illa)',
                'please': 'ദയവായി (Dayavayi)',
                'thank you': 'നന്ദി (Nandi)',
                'sorry': 'ക്ഷമിക്കണം (Kshemikkanam)'
            }
            
            if word_to_translate and word_to_translate in translations:
                return f"""✅ **Translation Found!**

**{word_to_translate.title()}** = {translations[word_to_translate]}

🔊 **Usage Example:**
• "This is {word_to_translate}" = "ഇത് {translations[word_to_translate].split('(')[0].strip()} ആണ്"

💡 **Related Words:** Try asking about: {', '.join(list(translations.keys())[:5])}"""
            
            elif word_to_translate:
                return f"""🤔 **Translation Request: "{word_to_translate}"**

I don't have that translation yet, but here are some similar words:

🔄 **Common Words I Know:**
• Water - വെള്ളം (Vellam)
• Food - ഭക്ഷണം (Bhakshanam)
• House - വീട് (Veedu)
• Love - സ്നേഹം (Sneham)
• Friend - സുഹൃത്ത് (Suhruthu)

Try asking: "What is water in Malayalam?" or "How do you say friend?"

*For advanced translations, we need the full Rasa system running.*"""
            
            else:
                return """🔄 **Translation Help**

I can translate common English words to Malayalam!

**How to ask:**
• "What is [word] in Malayalam?"
• "How do you say [word]?"
• "Translate [word] to Malayalam"

**Words I know:** water, food, house, love, friend, book, school, work, money, time, beautiful, happy, sad, yes, no, please, thank you, sorry

Try: "What is love in Malayalam?"!"""
        
        # Quiz and practice
        elif any(word in message_lower for word in ['quiz', 'test', 'practice', 'exercise']):
            questions = [
                "What does 'നമസ്കാരം' (Namaskaram) mean?",
                "How do you say 'thank you' in Malayalam?", 
                "What is the Malayalam word for 'water'?",
                "How do you say 'good morning' in Malayalam?"
            ]
            import random
            question = random.choice(questions)
            return f"""🧠 **Malayalam Quiz Time!**

**Question:** {question}

**Hint:** Think about common greetings and basic words we've learned!

After you answer, I'll give you the correct response and explanation.

**Need help?** Say "teach me greetings" or "teach me basic words" first!"""
        
        # Culture and Kerala information  
        elif any(word in message_lower for word in ['culture', 'kerala', 'tradition', 'festival']):
            return """🏛️ **Kerala Culture & Traditions**

**Famous Festivals:**
• ഓണം (Onam) - Harvest festival with flower carpets
• വിഷു (Vishu) - New Year with golden flowers
• തിരുവാതിര (Thiruvathira) - Women's dance festival

**Traditional Arts:**
• കഥകളി (Kathakali) - Classical dance-drama
• മോഹിനിയാട്ടം (Mohiniyattam) - Graceful dance form
• കലരിപ്പയറ്റ് (Kalaripayattu) - Ancient martial art

**Famous Foods:**
• സദ്യ (Sadhya) - Traditional feast on banana leaf
• പുട്ട് (Puttu) - Steamed rice cake
• അപ്പം (Appam) - Fermented rice pancake

Ask: "Tell me about Onam" or "What is Kathakali?" for more details!"""
        
        # Goodbye with encouragement
        elif any(word in message_lower for word in ['bye', 'goodbye', 'see you', 'വിട']):
            return """👋 വിട! (Vida!) Goodbye!

**Today's Learning Summary:**
You're making great progress with Malayalam! 

**Keep Practicing:**
• Try using Malayalam greetings with friends
• Practice pronunciation daily
• Watch Malayalam movies with subtitles

**Tomorrow's Goal:** Learn 5 new Malayalam words!

പിന്നെ കാണാം! (Pinne kaanam!) See you later! 🌟"""
        
        # Default response with smart suggestions
        else:
            # Try to detect what they might be asking about
            if any(word in message_lower for word in ['how', 'what', 'why', 'when', 'where']):
                return f"""🤔 I see you're asking: "{message}"

I'm VAKYAM AI, specialized in Malayalam learning! Let me help you with that.

**I can help you with:**
🗣️ **Language:** "Teach me greetings" or "What is love in Malayalam?"
📚 **Lessons:** "Learn numbers" or "Family words"  
🧠 **Practice:** "Quiz me" or "Test my knowledge"
🏛️ **Culture:** "Tell me about Kerala" or "Onam festival"

**Quick Examples:**
• "How do you say hello?" → Malayalam greeting lesson
• "What is water in Malayalam?" → Translation with pronunciation
• "Teach me numbers" → Complete numbers lesson

Try one of these, and I'll give you a detailed, helpful response! 😊"""
            
            else:
                return f"""💭 You said: "{message}"

I'm VAKYAM AI, your Malayalam learning assistant! 🇮🇳

**Popular Requests:**
🌟 "Teach me Malayalam greetings"
🌟 "What is [word] in Malayalam?"  
🌟 "Quiz me on Malayalam"
🌟 "Tell me about Kerala culture"

**Learning Paths:**
📖 **Beginner:** Start with greetings and basic words
🎯 **Intermediate:** Learn family terms and numbers
🏆 **Advanced:** Practice conversations and culture

**Just ask me anything like:**
• "How do you say good morning?"
• "Teach me Malayalam numbers"  
• "What does നമസ്കാരം mean?"

Ready to learn? Pick a topic above! 🚀"""
    
    # Use enhanced smart responses
    response_message = get_smart_response(user_message)
    logger.info("Using simple response")
    
    return jsonify({
        "messages": [response_message],
        "timestamp": int(current_time),
        "sender": "bot"
    })

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return render_template('500.html'), 500

@app.before_request
def log_request_info():
    logger.debug(f"Request: {request.method} {request.url}")

@app.after_request
def log_response_info(response):
    logger.debug(f"Response: {response.status_code}")
    # Add security headers
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response

if __name__ == '__main__':
    # Production-ready configuration
    port = int(os.environ.get('PORT', 3000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    host = os.environ.get('HOST', '127.0.0.1')
    
    if debug:
        logger.warning("Running in debug mode - not suitable for production!")
    
    logger.info(f"Starting Flask app on {host}:{port} (debug={debug})")
    app.run(debug=debug, port=port, host=host, threaded=True)
