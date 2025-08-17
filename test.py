

from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# Load translation models
model_en_ml = AutoModelForSeq2SeqLM.from_pretrained("Helsinki-NLP/opus-mt-en-ml")
tokenizer_en_ml = AutoTokenizer.from_pretrained("Helsinki-NLP/opus-mt-en-ml")
model_ml_en = AutoModelForSeq2SeqLM.from_pretrained("Helsinki-NLP/opus-mt-ml-en")
tokenizer_ml_en = AutoTokenizer.from_pretrained("Helsinki-NLP/opus-mt-ml-en")

# Translation function
def translate(text, target_language):
    if target_language == "malayalam":
        tokenizer, model = tokenizer_en_ml, model_en_ml
    else:
        tokenizer, model = tokenizer_ml_en, model_ml_en

    inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True)
    outputs = model.generate(**inputs)
    return tokenizer.decode(outputs[0], skip_special_tokens=True)

# Test translations
test_sentences = [
    {"text": "Hello, how are you?", "target_language": "malayalam"},
    {"text": "നമസ്കാരം, നിങ്ങൾക്ക് സുഖമാണോ?", "target_language": "english"},
]

for test in test_sentences:
    translated = translate(test["text"], test["target_language"])
    print(f"Original: {test['text']}")
    print(f"Translated: {translated}")