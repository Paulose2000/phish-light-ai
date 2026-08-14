import os
import re
import pandas as pd
from sklearn.model_selection import train_test_split

# --- CONFIGURATION ---
INPUT_CSV = "raw_phishing_data.csv"   # Your saved raw dataset
OUTPUT_DIR = "./data"                 # Folder to store train.csv & test.csv
TEST_SIZE = 0.20                      # 80% Train, 20% Test split
RANDOM_STATE = 42                     # Seed for reproducible splits

def sanitize_text(text: str) -> str:
    """Cleans text and strips dangerous CSV formula prefixes."""
    if not isinstance(text, str):
        return ""
    # Strip formula prefixes (=, +, -, @, |)
    text = text.lstrip("=+ -@|")
    # Normalize extra whitespace
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def process_data():
    if not os.path.exists(INPUT_CSV):
        print(f" Error: '{INPUT_CSV}' not found in project directory!")
        return

    print(f" Reading '{INPUT_CSV}'...")
    df = pd.read_csv(INPUT_CSV, dtype=str)
    print(f"Original Row Count: {len(df)}")
    print(f"Detected Columns: {list(df.columns)}")

    # --- 1. COLUMN IDENTIFICATION & STANDARDIZATION ---
    # Automatically map varying dataset column names to standard 'text' and 'label'
    text_col = None
    label_col = None

    for col in df.columns:
        col_lower = col.lower().strip()
        if col_lower in ["text", "email text", "body", "email_text", "text_combined"]:
            text_col = col
        elif col_lower in ["label", "email type", "target", "phishing", "class"]:
            label_col = col

    if not text_col or not label_col:
        # Fallback to first two columns if specific names aren't matched
        text_col, label_col = df.columns[0], df.columns[1]
        print(f"Column names not explicitly recognized. Using '{text_col}' for text and '{label_col}' for label.")

    df = df[[text_col, label_col]].rename(columns={text_col: "text", label_col: "label"})

    # --- 2. LABEL NORMALIZATION ---
    # Standardize labels to integers: 0 = Safe/Ham, 1 = Phishing
    label_mapping = {
        "0": 0, "1": 1, 0: 0, 1: 1,
        "ham": 0, "safe": 0, "legitimate": 0, "safe email": 0,
        "phishing": 1, "spam": 1, "phishing email": 1, "bad": 1
    }
    
    df["label"] = df["label"].astype(str).str.lower().str.strip().map(label_mapping)

    # --- 3. CLEANING & SANITIZING ---
    print("Cleaning, sanitizing, and removing duplicates...")
    df = df.dropna(subset=["text", "label"])
    df["text"] = df["text"].apply(sanitize_text)
    df = df[df["text"].str.len() > 10]  # Remove empty or extremely short invalid strings
    df["label"] = df["label"].astype(int)
    df = df.drop_duplicates(subset=["text"])

    print(f"Cleaned Row Count: {len(df)}")
    print("\nClass Distribution (0 = Safe, 1 = Phishing):")
    print(df["label"].value_counts().to_string())

    # --- 4. STRATIFIED TRAIN/TEST SPLIT ---
    print(f"\nSplitting dataset ({int((1-TEST_SIZE)*100)}% Train / {int(TEST_SIZE*100)}% Test)...")
    train_df, test_df = train_test_split(
        df,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=df["label"]
    )

    # --- 5. SAVE FILES ---
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    train_path = os.path.join(OUTPUT_DIR, "train.csv")
    test_path = os.path.join(OUTPUT_DIR, "test.csv")

    train_df.to_csv(train_path, index=False, encoding="utf-8")
    test_df.to_csv(test_path, index=False, encoding="utf-8")

    print("\n Dataset processing complete!")
    print(f"  ├── Saved: {train_path} ({len(train_df)} samples)")
    print(f"  └── Saved: {test_path} ({len(test_df)} samples)")

if __name__ == "__main__":
    process_data()