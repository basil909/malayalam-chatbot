import nltk
import logging
import os
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def download_nltk_data():
    """Download required NLTK data with error handling"""
    try:
        # Set NLTK data path to project directory if not set
        nltk_data_dir = os.environ.get('NLTK_DATA', str(Path.home() / 'nltk_data'))
        if not os.path.exists(nltk_data_dir):
            os.makedirs(nltk_data_dir, exist_ok=True)
        
        # Required NLTK datasets
        datasets = [
            'punkt',
            'punkt_tab',
            'averaged_perceptron_tagger',
            'wordnet',
            'stopwords',
            'vader_lexicon'
        ]
        
        logger.info("Downloading NLTK data...")
        
        for dataset in datasets:
            try:
                logger.info(f"Downloading {dataset}...")
                nltk.download(dataset, quiet=True)
                logger.info(f"Successfully downloaded {dataset}")
            except Exception as e:
                logger.error(f"Failed to download {dataset}: {e}")
                # Continue with other datasets
                continue
        
        logger.info("NLTK data download completed!")
        
        # Verify downloads
        try:
            import nltk.data
            nltk.data.find('tokenizers/punkt')
            logger.info("NLTK data verification successful")
        except LookupError as e:
            logger.warning(f"NLTK data verification failed: {e}")
            
    except Exception as e:
        logger.error(f"Failed to download NLTK data: {e}")
        raise

if __name__ == '__main__':
    download_nltk_data() 