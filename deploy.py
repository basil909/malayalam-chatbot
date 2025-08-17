#!/usr/bin/env python3
"""
Production deployment script for VAKYAM AI
"""
import os
import sys
import subprocess
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_environment():
    """Check if all required environment variables are set"""
    required_vars = [
        'SECRET_KEY',
        'FLASK_ENV',
        'RASA_API_URL',
        'HF_HOME'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.environ.get(var):
            missing_vars.append(var)
    
    if missing_vars:
        logger.error(f"Missing required environment variables: {', '.join(missing_vars)}")
        logger.info("Please check .env.example for required variables")
        return False
    
    return True

def setup_directories():
    """Create necessary directories"""
    directories = [
        'logs',
        '.cache',
        '.cache/huggingface',
        'static/uploads',
        'instance'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory: {directory}")

def install_dependencies():
    """Install Python dependencies"""
    logger.info("Installing Python dependencies...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True, capture_output=True, text=True)
        logger.info("Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install dependencies: {e}")
        logger.error(f"Error output: {e.stderr}")
        return False
    return True

def download_models():
    """Download required ML models"""
    logger.info("Downloading required models...")
    try:
        # Download NLTK data
        subprocess.run([sys.executable, 'download_nltk_data.py'], check=True)
        
        # Download emoji picker assets
        subprocess.run([sys.executable, 'download_emoji_picker.py'], check=True)
        
        logger.info("Models downloaded successfully")
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to download models: {e}")
        return False
    return True

def run_tests():
    """Run basic tests"""
    logger.info("Running tests...")
    try:
        # Basic import test
        subprocess.run([sys.executable, '-c', 'import app; print("App imports successfully")'], 
                      check=True, capture_output=True, text=True)
        logger.info("Basic tests passed")
    except subprocess.CalledProcessError as e:
        logger.error(f"Tests failed: {e}")
        return False
    return True

def main():
    """Main deployment function"""
    logger.info("Starting VAKYAM AI deployment...")
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    # Setup directories
    setup_directories()
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Download models
    if not download_models():
        logger.warning("Model download failed, but continuing...")
    
    # Run tests
    if not run_tests():
        logger.warning("Tests failed, but continuing...")
    
    logger.info("Deployment completed successfully!")
    logger.info("To start the application, run: python app.py")
    
    # Print helpful information
    print("\n" + "="*50)
    print("VAKYAM AI - Deployment Complete")
    print("="*50)
    print(f"Environment: {os.environ.get('FLASK_ENV', 'development')}")
    print(f"Host: {os.environ.get('HOST', '127.0.0.1')}")
    print(f"Port: {os.environ.get('PORT', '3000')}")
    print(f"Debug: {os.environ.get('FLASK_DEBUG', 'False')}")
    print("\nNext steps:")
    print("1. Start Rasa server: rasa run --enable-api --cors '*'")
    print("2. Start Rasa actions: rasa run actions")
    print("3. Start Flask app: python app.py")
    print("="*50)

if __name__ == '__main__':
    main()