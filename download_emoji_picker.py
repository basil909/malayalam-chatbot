import os
import requests
import logging
from pathlib import Path
import hashlib

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def verify_file_integrity(filepath, expected_hash=None):
    """Verify downloaded file integrity"""
    if not expected_hash:
        return True
    
    try:
        with open(filepath, 'rb') as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()
        return file_hash == expected_hash
    except Exception as e:
        logger.error(f"Error verifying file {filepath}: {e}")
        return False

def download_emoji_picker():
    """Download emoji picker assets with error handling and verification"""
    try:
        # Create emoji-picker directory if it doesn't exist
        static_dir = Path('static')
        emoji_dir = static_dir / 'emoji-picker'
        emoji_dir.mkdir(parents=True, exist_ok=True)
        
        # GitHub raw content URLs with version pinning
        files = {
            'index.css': {
                'url': 'https://raw.githubusercontent.com/nolanlawson/emoji-picker-element/v1.16.0/dist/index.css',
                'hash': None  # Add hash if needed for verification
            },
            'index.js': {
                'url': 'https://raw.githubusercontent.com/nolanlawson/emoji-picker-element/v1.16.0/dist/index.js',
                'hash': None  # Add hash if needed for verification
            }
        }
        
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'VAKYAM-AI/1.0'
        })
        
        for filename, file_info in files.items():
            filepath = emoji_dir / filename
            
            # Skip if file already exists and is valid
            if filepath.exists() and verify_file_integrity(filepath, file_info.get('hash')):
                logger.info(f'{filename} already exists and is valid')
                continue
            
            try:
                logger.info(f'Downloading {filename}...')
                response = session.get(file_info['url'], timeout=30)
                response.raise_for_status()
                
                # Write file
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                # Verify integrity if hash provided
                if file_info.get('hash') and not verify_file_integrity(filepath, file_info['hash']):
                    logger.error(f'File integrity check failed for {filename}')
                    filepath.unlink()  # Remove corrupted file
                    continue
                
                logger.info(f'Successfully downloaded {filename} ({len(response.content)} bytes)')
                
            except requests.RequestException as e:
                logger.error(f'Network error downloading {filename}: {e}')
            except IOError as e:
                logger.error(f'File I/O error for {filename}: {e}')
            except Exception as e:
                logger.error(f'Unexpected error downloading {filename}: {e}')
        
        logger.info('Emoji picker download completed')
        
    except Exception as e:
        logger.error(f'Failed to setup emoji picker: {e}')
        raise

if __name__ == '__main__':
    download_emoji_picker() 