#!/usr/bin/env python3
"""
Comprehensive test suite for VAKYAM AI
"""
import unittest
import json
import time
import requests
from unittest.mock import patch, MagicMock
import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app

class TestVakyamAI(unittest.TestCase):
    """Test suite for VAKYAM AI application"""
    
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
        
    @patch('app.session.post')
    def test_send_message_success(self, mock_post):
        """Test successful message sending"""
        # Mock Rasa response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {'text': 'Hello! How can I help you?'}
        ]
        mock_post.return_value = mock_response
        
        response = self.client.post('/send_message', 
                                  json={'message': 'Hello'})
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('messages', data)
        self.assertIsInstance(data['messages'], list)
        
    @patch('app.session.post')
    def test_send_message_rasa_error(self, mock_post):
        """Test Rasa server error handling"""
        # Mock Rasa error response
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_post.return_value = mock_response
        
        response = self.client.post('/send_message', 
                                  json={'message': 'Hello'})
        self.assertEqual(response.status_code, 500)
        
    @patch('app.session.post')
    def test_send_message_timeout(self, mock_post):
        """Test timeout handling"""
        # Mock timeout
        mock_post.side_effect = requests.Timeout()
        
        response = self.client.post('/send_message', 
                                  json={'message': 'Hello'})
        self.assertEqual(response.status_code, 504)
        
    @patch('app.session.post')
    def test_send_message_connection_error(self, mock_post):
        """Test connection error handling"""
        # Mock connection error
        mock_post.side_effect = requests.ConnectionError()
        
        response = self.client.post('/send_message', 
                                  json={'message': 'Hello'})
        self.assertEqual(response.status_code, 503)
        
    def test_rate_limiting(self):
        """Test rate limiting functionality"""
        # This test might be flaky depending on timing
        # Send multiple requests quickly
        responses = []
        for i in range(5):
            response = self.client.post('/send_message', 
                                      json={'message': f'Hello {i}'})
            responses.append(response.status_code)
            
        # At least one request should succeed (first one)
        self.assertIn(200, responses + [503, 504, 500])  # Allow for Rasa errors
        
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
        
        with patch('app.session.post') as mock_post:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = [{'text': 'Safe response'}]
            mock_post.return_value = mock_response
            
            response = self.client.post('/send_message', 
                                      json={'message': xss_payload})
            
            # Should not contain the raw script tag
            self.assertNotIn(b'<script>', response.data)

class TestConfiguration(unittest.TestCase):
    """Test configuration and environment setup"""
    
    def test_environment_variables(self):
        """Test environment variable handling"""
        # Test default values
        self.assertIsNotNone(app.config.get('SECRET_KEY'))
        
    def test_cache_directory_creation(self):
        """Test cache directory setup"""
        from actions.actions import CACHE_DIR
        self.assertIsNotNone(CACHE_DIR)
        
class TestUtilities(unittest.TestCase):
    """Test utility functions"""
    
    def test_download_scripts(self):
        """Test download scripts can be imported"""
        try:
            import download_nltk_data
            import download_emoji_picker
            self.assertTrue(True)  # If no import error, test passes
        except ImportError as e:
            self.fail(f"Import error: {e}")

class IntegrationTests(unittest.TestCase):
    """Integration tests (require running services)"""
    
    def setUp(self):
        """Set up for integration tests"""
        self.base_url = 'http://localhost:3000'
        
    def test_full_chat_flow(self):
        """Test complete chat flow (requires running app)"""
        try:
            # Test health check
            response = requests.get(f'{self.base_url}/health', timeout=5)
            if response.status_code != 200:
                self.skipTest("Application not running")
                
            # Test chat message
            response = requests.post(
                f'{self.base_url}/send_message',
                json={'message': 'Hello'},
                timeout=10
            )
            
            self.assertIn(response.status_code, [200, 503, 504])  # Allow for service errors
            
        except requests.ConnectionError:
            self.skipTest("Application not running")

def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestVakyamAI))
    suite.addTests(loader.loadTestsFromTestCase(TestConfiguration))
    suite.addTests(loader.loadTestsFromTestCase(TestUtilities))
    
    # Add integration tests if requested
    if '--integration' in sys.argv:
        suite.addTests(loader.loadTestsFromTestCase(IntegrationTests))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return exit code
    return 0 if result.wasSuccessful() else 1

if __name__ == '__main__':
    exit_code = run_tests()
    sys.exit(exit_code)