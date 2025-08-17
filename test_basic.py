#!/usr/bin/env python3
"""
Basic test suite for VAKYAM AI (without heavy ML dependencies)
"""
import unittest
import json
import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app

class TestBasicFunctionality(unittest.TestCase):
    """Basic tests without ML dependencies"""
    
    def setUp(self):
        """Set up test client"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get('/health')
        self.assertIn(response.status_code, [200, 503])  # 503 if Rasa is down
        
        data = json.loads(response.data)
        self.assertIn('status', data)
        self.assertIn('timestamp', data)
        self.assertIn('services', data)
        
    def test_entry_page(self):
        """Test main entry page"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'VAKYAM AI', response.data)
        
    def test_chat_page(self):
        """Test chat interface page"""
        response = self.client.get('/chat')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'chat', response.data.lower())
        
    def test_send_message_validation(self):
        """Test message validation"""
        # Test empty message
        response = self.client.post('/send_message', 
                                  json={'message': ''})
        self.assertEqual(response.status_code, 400)
        
        # Test missing message
        response = self.client.post('/send_message', 
                                  json={})
        self.assertEqual(response.status_code, 400)
        
        # Test invalid JSON
        response = self.client.post('/send_message', 
                                  data='invalid json',
                                  content_type='application/json')
        self.assertEqual(response.status_code, 400)
        
    def test_send_message_too_long(self):
        """Test message length validation"""
        long_message = 'a' * 1001  # Exceeds 1000 char limit
        response = self.client.post('/send_message', 
                                  json={'message': long_message})
        self.assertEqual(response.status_code, 400)
        
    def test_security_headers(self):
        """Test security headers are present"""
        response = self.client.get('/')
        
        # Check for security headers
        headers = response.headers
        self.assertIn('X-Content-Type-Options', headers)
        self.assertIn('X-Frame-Options', headers)
        self.assertIn('X-XSS-Protection', headers)
        
    def test_404_handling(self):
        """Test 404 error handling"""
        response = self.client.get('/nonexistent-page')
        self.assertEqual(response.status_code, 404)
        
    def test_xss_protection(self):
        """Test XSS protection in message handling"""
        xss_payload = '<script>alert("xss")</script>'
        
        # This will fail to connect to Rasa, but should still sanitize input
        response = self.client.post('/send_message', 
                                  json={'message': xss_payload})
        
        # Should not contain the raw script tag in any response
        self.assertNotIn(b'<script>', response.data)

class TestConfiguration(unittest.TestCase):
    """Test configuration and environment setup"""
    
    def test_environment_variables(self):
        """Test environment variable handling"""
        # Test default values
        self.assertIsNotNone(app.config.get('SECRET_KEY'))
        
    def test_app_import(self):
        """Test that the app can be imported successfully"""
        from app import app
        self.assertIsNotNone(app)

def run_basic_tests():
    """Run basic tests only"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestBasicFunctionality))
    suite.addTests(loader.loadTestsFromTestCase(TestConfiguration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return exit code
    return 0 if result.wasSuccessful() else 1

if __name__ == '__main__':
    print("Running basic tests (without ML dependencies)...")
    exit_code = run_basic_tests()
    sys.exit(exit_code)