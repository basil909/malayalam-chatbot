#!/usr/bin/env python3
"""
Production startup script for VAKYAM AI
Handles dependency management and graceful startup
"""
import os
import sys
import subprocess
import logging
import time
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        logger.error("Python 3.8 or higher is required")
        return False
    logger.info(f"Python version: {sys.version}")
    return True

def install_dependencies():
    """Install or upgrade dependencies"""
    logger.info("Installing/upgrading dependencies...")
    try:
        # First, ensure we have compatible numpy
        subprocess.run([
            sys.executable, '-m', 'pip', 'install', 
            'numpy<2.0.0', '--upgrade'
        ], check=True, capture_output=True, text=True)
        
        # Install other dependencies
        subprocess.run([
            sys.executable, '-m', 'pip', 'install', 
            '-r', 'requirements.txt', '--upgrade'
        ], check=True, capture_output=True, text=True)
        
        logger.info("Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install dependencies: {e}")
        logger.error(f"Error output: {e.stderr}")
        return False

def setup_environment():
    """Setup environment variables and directories"""
    logger.info("Setting up environment...")
    
    # Create necessary directories
    directories = [
        'logs',
        '.cache',
        '.cache/huggingface',
        'static/uploads',
        'monitoring'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory: {directory}")
    
    # Set default environment variables if not set
    env_defaults = {
        'FLASK_ENV': 'development',
        'FLASK_DEBUG': 'False',
        'SECRET_KEY': 'dev-key-change-in-production',
        'LOG_LEVEL': 'INFO',
        'HF_HOME': str(Path('.cache/huggingface').absolute()),
        'TRANSFORMERS_CACHE': str(Path('.cache/huggingface').absolute())
    }
    
    for key, default_value in env_defaults.items():
        if key not in os.environ:
            os.environ[key] = default_value
            logger.info(f"Set {key}={default_value}")
    
    return True

def check_rasa_availability():
    """Check if Rasa server is available"""
    try:
        import requests
        rasa_url = os.environ.get('RASA_API_URL', 'http://localhost:5005')
        response = requests.get(f'{rasa_url}/status', timeout=5)
        if response.status_code == 200:
            logger.info("Rasa server is available")
            return True
        else:
            logger.warning(f"Rasa server returned status {response.status_code}")
            return False
    except Exception as e:
        logger.warning(f"Rasa server not available: {e}")
        return False

def download_required_data():
    """Download required NLTK data and other assets"""
    logger.info("Downloading required data...")
    
    try:
        # Download emoji picker (safe to run)
        subprocess.run([sys.executable, 'download_emoji_picker.py'], 
                      check=True, capture_output=True, text=True)
        logger.info("Emoji picker downloaded successfully")
    except subprocess.CalledProcessError as e:
        logger.warning(f"Failed to download emoji picker: {e}")
    
    # Skip NLTK download if it causes issues
    try:
        # Test if we can import nltk without issues
        import nltk
        logger.info("NLTK is available")
    except ImportError as e:
        logger.warning(f"NLTK not available: {e}")
    except Exception as e:
        logger.warning(f"NLTK import error: {e}")

def run_basic_tests():
    """Run basic functionality tests"""
    logger.info("Running basic tests...")
    try:
        result = subprocess.run([sys.executable, 'test_basic.py'], 
                              capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            logger.info("Basic tests passed")
            return True
        else:
            logger.warning(f"Basic tests failed: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        logger.warning("Basic tests timed out")
        return False
    except Exception as e:
        logger.warning(f"Could not run basic tests: {e}")
        return False

def start_application():
    """Start the Flask application"""
    logger.info("Starting VAKYAM AI application...")
    
    # Import and start the app
    try:
        from app import app
        
        # Get configuration
        port = int(os.environ.get('PORT', 3000))
        host = os.environ.get('HOST', '127.0.0.1')
        debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
        
        logger.info(f"Starting server on {host}:{port} (debug={debug})")
        
        # Start the application
        app.run(host=host, port=port, debug=debug, threaded=True)
        
    except ImportError as e:
        logger.error(f"Failed to import app: {e}")
        return False
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        return False

def main():
    """Main startup function"""
    logger.info("=" * 50)
    logger.info("VAKYAM AI - Starting Application")
    logger.info("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Setup environment
    if not setup_environment():
        logger.error("Failed to setup environment")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        logger.error("Failed to install dependencies")
        sys.exit(1)
    
    # Download required data
    download_required_data()
    
    # Run basic tests
    if not run_basic_tests():
        logger.warning("Basic tests failed, but continuing...")
    
    # Check Rasa availability
    rasa_available = check_rasa_availability()
    if not rasa_available:
        logger.warning("Rasa server not available - some features may not work")
        logger.info("To start Rasa server:")
        logger.info("  1. rasa run --enable-api --cors '*'")
        logger.info("  2. rasa run actions")
    
    # Start application
    logger.info("All checks completed. Starting application...")
    start_application()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Application stopped by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)