import pandas as pd
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
from datasets import Dataset

BASE_MODEL_FOLDER = "./model_files"
TRAINED_MODEL_FOLDER = "./trained_phishing_model"
TRAIN_FILE = "./data/train.csv"
TEST_FILE = "./data/test.csv"

# --- 1. LOAD MODEL & DATA ---
print("\n--- 1. PREPARING DATA FOR TRAINING ---")
tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL_FOLDER)
base_model = AutoModelForSequenceClassification.from_pretrained(
    BASE_MODEL_FOLDER, 
    num_labels=2, 
    use_safetensors=True
)

train_df = pd.read_csv(TRAIN_FILE)
test_df = pd.read_csv(TEST_FILE)

# Convert DataFrames into Hugging Face Datasets
train_dataset = Dataset.from_pandas(train_df)
test_dataset = Dataset.from_pandas(test_df)

def convert_text_to_tokens(batch):
    return tokenizer(batch["text"], padding="max_length", truncation=True, max_length=512)

print("Converting email text into numerical tokens...")
train_tokens = train_dataset.map(convert_text_to_tokens, batched=True)
test_tokens = test_dataset.map(convert_text_to_tokens, batched=True)

# --- 2. TRAIN THE MODEL ---
print("\n--- 2. TRAINING THE PHISHING DETECTOR ---")
training_rules = TrainingArguments(
    output_dir=TRAINED_MODEL_FOLDER,
    num_train_epochs=2,              # Loop over training data 2 times
    per_device_train_batch_size=8,   # Process 8 emails per step
    learning_rate=2e-5,
    save_safetensors=True,
    logging_steps=50,
    save_strategy="epoch"
)

trainer = Trainer(
    model=base_model,
    args=training_rules,
    train_dataset=train_tokens,
    eval_dataset=test_tokens
)

print("Training in progress...")
trainer.train()

# Save the updated weights safely
base_model.save_pretrained(TRAINED_MODEL_FOLDER, safe_serialization=True)
tokenizer.save_pretrained(TRAINED_MODEL_FOLDER)
print(f"✅ Trained model saved successfully to '{TRAINED_MODEL_FOLDER}'!")