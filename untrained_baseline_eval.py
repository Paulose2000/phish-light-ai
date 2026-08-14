import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_FOLDER = "./model_files"
TEST_FILE = "./data/test.csv"

print("\n--- 1. LOADING UNTUNED BASELINE MODEL ---")
tokenizer = AutoTokenizer.from_pretrained(MODEL_FOLDER)
model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_FOLDER, 
    num_labels=2, 
    use_safetensors=True
)
model.eval()

# Helper function to predict a single email text
def predict_email(text):
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
    with torch.no_grad():
        outputs = model(**inputs)
    prediction = outputs.logits.argmax(dim=-1).item()
    return prediction

print("--- 2. RUNNING BASELINE EVALUATION ---")
test_df = pd.read_csv(TEST_FILE)

# Take 100 sample emails for a quick initial check
sample_test = test_df.head(100)
correct_count = 0

for index, row in sample_test.iterrows():
    prediction = predict_email(row["text"])
    if prediction == row["label"]:
        correct_count += 1

baseline_score = (correct_count / len(sample_test)) * 100

print("\n" + "=" * 45)
print(" BASELINE MODEL EVALUATION RESULT")
print("=" * 45)
print(f"Total Emails Tested : {len(sample_test)}")
print(f"Correct Predictions : {correct_count}")
print(f"Baseline Accuracy   : {baseline_score:.1f}%")
print("=" * 45)
print(f"Note: ~50% accuracy is expected because the untuned classification head acts like random guessing.")