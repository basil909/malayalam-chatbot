import os
os.environ["HF_HOME"] = "D:/huggingface_cache"         # Use a directory with more space
os.environ["TRANSFORMERS_CACHE"] = "D:/huggingface_cache"

from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

# Define model names for English-to-Malayalam and Malayalam-to-English translations.
model_name_en_ml = "Helsinki-NLP/opus-mt-en-ml"
model_name_ml_en = "Helsinki-NLP/opus-mt-ml-en"

# Load tokenizers and models.
tokenizer_en_ml = AutoTokenizer.from_pretrained(model_name_en_ml)
model_en_ml = AutoModelForSeq2SeqLM.from_pretrained(model_name_en_ml)

tokenizer_ml_en = AutoTokenizer.from_pretrained(model_name_ml_en)
model_ml_en = AutoModelForSeq2SeqLM.from_pretrained(model_name_ml_en)

def translate_text(text: str, target_language: str) -> str:
    """
    Translates the input text to the target language.
    target_language should be either "malayalam" or "english".
    """
    if target_language == "malayalam":
        tokenizer, model = tokenizer_en_ml, model_en_ml
    else:
        tokenizer, model = tokenizer_ml_en, model_ml_en

    inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True)
    translated_ids = model.generate(**inputs)
    translated_text = tokenizer.decode(translated_ids[0], skip_special_tokens=True)
    return translated_text

# Test the translation function with sample inputs.
if __name__ == "__main__":
    test_sentences = [
        "cat",
        "dog",
        "how are you?",
        "I love programming."
    ]
    target_lang = "malayalam"
    
    for sentence in test_sentences:
        translation = translate_text(sentence, target_lang)
        print(f"'{sentence}' in {target_lang} is: {translation}")
