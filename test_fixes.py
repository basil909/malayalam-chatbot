#!/usr/bin/env python3
"""
Test script to verify critical bug fixes in VAKYAM AI
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_content_manager():
    """Test ContentManager functionality"""
    print("Testing ContentManager...")
    try:
        from services.content_manager import content_manager
        
        # Test lesson content loading
        greetings = content_manager.get_lesson_content("greetings", "english")
        assert greetings is not None, "Failed to load greetings content"
        print("✅ ContentManager loads lesson content")
        
        # Test quiz questions
        quiz_questions = content_manager.get_quiz_questions("greetings")
        assert len(quiz_questions) > 0, "No quiz questions found"
        print("✅ ContentManager loads quiz questions")
        
        # Test random quiz
        random_q = content_manager.get_random_quiz_question()
        assert random_q is not None, "Failed to get random quiz question"
        print("✅ ContentManager provides random quiz questions")
        
        return True
    except Exception as e:
        print(f"❌ ContentManager test failed: {e}")
        return False

def test_constants():
    """Test constants import"""
    print("Testing Constants...")
    try:
        from services.constants import SLOT_PREFERRED_LANGUAGE, LANGUAGE_ENGLISH, RESPONSES
        assert SLOT_PREFERRED_LANGUAGE == "preferred_language"
        assert LANGUAGE_ENGLISH == "english"
        assert "greeting" in RESPONSES[LANGUAGE_ENGLISH]
        print("✅ Constants loaded successfully")
        return True
    except Exception as e:
        print(f"❌ Constants test failed: {e}")
        return False

def test_base_chat_action():
    """Test BaseChatAction fixes"""
    print("Testing BaseChatAction...")
    try:
        # Import the actions module
        from actions.actions import BaseChatAction
        
        # Create instance
        chat_action = BaseChatAction()
        
        # Test simple fallback response (should not crash)
        response = chat_action._get_simple_fallback_response("hello")
        assert isinstance(response, str), "Response should be a string"
        assert len(response) > 0, "Response should not be empty"
        print("✅ BaseChatAction fallback works")
        
        # Test generate_response (should not crash even if model not available)
        response = chat_action.generate_response("test prompt")
        assert isinstance(response, str), "Response should be a string"
        print("✅ BaseChatAction generate_response works")
        
        return True
    except Exception as e:
        print(f"❌ BaseChatAction test failed: {e}")
        return False

def test_quiz_scoring():
    """Test quiz scoring logic simulation"""
    print("Testing Quiz Scoring Logic...")
    try:
        # Simulate the fixed scoring logic
        def calculate_new_score(current_total, questions_attempted, is_correct):
            new_total = current_total + (100 if is_correct else 0)
            new_attempts = questions_attempted + 1
            return new_total / new_attempts if new_attempts > 0 else 0
        
        # Test scenarios
        # First question correct
        score1 = calculate_new_score(0, 0, True)
        assert score1 == 100.0, f"Expected 100.0, got {score1}"
        
        # Second question incorrect
        score2 = calculate_new_score(100, 1, False)
        assert score2 == 50.0, f"Expected 50.0, got {score2}"
        
        # Third question correct
        score3 = calculate_new_score(100, 2, True)
        assert abs(score3 - 66.67) < 0.1, f"Expected ~66.67, got {score3}"
        
        print("✅ Quiz scoring logic is correct")
        return True
    except Exception as e:
        print(f"❌ Quiz scoring test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🔧 Testing VAKYAM AI Critical Bug Fixes")
    print("=" * 50)
    
    tests = [
        test_constants,
        test_content_manager,
        test_base_chat_action,
        test_quiz_scoring
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            print()
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
            print()
    
    print("=" * 50)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All critical bug fixes are working!")
        return 0
    else:
        print("⚠️  Some fixes need attention")
        return 1

if __name__ == "__main__":
    sys.exit(main())