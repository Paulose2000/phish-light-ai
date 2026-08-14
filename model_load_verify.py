from transformers import AutoModelForSequenceClassification, AutoTokenizer

model_path = "./model_files"

# Load tokenizer and model strictly using safetensors
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForSequenceClassification.from_pretrained(model_path, use_safetensors=True)

print("SafeTensors model loaded successfully!")