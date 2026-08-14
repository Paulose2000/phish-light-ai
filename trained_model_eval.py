import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

TRAINED_MODEL_FOLDER = "./trained_phishing_model"
TEST_FILE = "./data/test.csv"

# --- 1. LOAD TRAINED MODEL ---
print("\n--- 1. LOADING TRAINED PHISHING DETECTOR ---")
tokenizer = AutoTokenizer.from_pretrained(TRAINED_MODEL_FOLDER)
trained_model = AutoModelForSequenceClassification.from_pretrained(
    TRAINED_MODEL_FOLDER, 
    use_safetensors=True
)
trained_model.eval()

# Helper function to predict a single email
def predict_email(text):
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
    with torch.no_grad():
        outputs = trained_model(**inputs)
    return outputs.logits.argmax(dim=-1).item()

# --- 2. EVALUATE ON TEST DATASET ---
print("--- 2. RUNNING EVALUATION ON TEST EMAILS ---")
test_df = pd.read_csv(TEST_FILE)

phishing_emails = test_df[test_df["label"] == 1]
total_phishing = len(phishing_emails)
phishing_caught = 0

print(f"Analyzing all {total_phishing} phishing emails in the test set...")

for index, row in phishing_emails.iterrows():
    pred = predict_email(row["text"])
    if pred == 1:
        phishing_caught += 1

success_rate = (phishing_caught / total_phishing) * 100

# --- 3. PRINT SUMMARY REPORT ---
print("\n" + "=" * 50)
print("             TRAINED MODEL SUMMARY REPORT          ")
print("=" * 50)
print(f"Total Phishing Emails in Test Data : {total_phishing}")
print(f"Correctly Identified as Phishing   : {phishing_caught}")
print(f"Phishing Emails Missed             : {total_phishing - phishing_caught}")
print(f"Phishing Detection Success Rate    : {success_rate:.2f}%")
print("=" * 50)