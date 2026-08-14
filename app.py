import re
import unicodedata
import torch
import streamlit as st
from transformers import AutoTokenizer, AutoModelForSequenceClassification

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Phish-Light AI Chatbot",
    page_icon="🛡️",
    layout="centered"
)

MODEL_PATH = "./trained_phishing_model"

# Keywords heuristic check
SUSPICIOUS_KEYWORDS = [
    "urgent", "immediately", "verify", "suspended", "password", 
    "bank", "account", "login", "ssn", "credentials", "unauthorized", 
    "limited", "security alert", "action required", "refund", "wire transfer"
]

# --- LOAD MODEL (CACHED) ---
@st.cache_resource
def load_phishing_model():
    """Loads tokenizer and SafeTensors model once into memory."""
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_PATH, 
        use_safetensors=True
    )
    model.eval()
    return tokenizer, model

tokenizer, model = load_phishing_model()

# --- PREPROCESSING & INFERENCE ---
def sanitize_text(text: str) -> str:
    """Removes zero-width spaces and normalizes Unicode homoglyphs."""
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"[\u200B-\u200D\uFEFF]", "", text)
    return re.sub(r"\s+", " ", text).strip()

def analyze_email(email_text: str):
    cleaned = sanitize_text(email_text)

    # Heuristic keyword check
    found_keywords = [
        kw for kw in SUSPICIOUS_KEYWORDS 
        if re.search(r"\b" + re.escape(kw) + r"\b", cleaned, re.IGNORECASE)
    ]

    # Model inference
    inputs = tokenizer(
        cleaned, 
        return_tensors="pt", 
        truncation=True, 
        padding=True, 
        max_length=512
    )

    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=-1)[0]

    safe_score = probs[0].item() * 100
    phish_score = probs[1].item() * 100
    is_phishing = phish_score >= 50.0

    return {
        "is_phishing": is_phishing,
        "phish_score": phish_score,
        "safe_score": safe_score,
        "keywords": found_keywords,
        "tokens": inputs["input_ids"].shape[1]
    }

# --- UI HEADER & SIDEBAR ---
st.title("🛡️ Phish-Light AI Assistant")
st.caption("Paste suspicious email text or headers below for instant on-device phishing analysis.")

with st.sidebar:
    st.header("⚙️ Model Details")
    st.markdown("""
    - **Architecture:** DistilBERT
    - **Format:** SafeTensors
    - **Privacy:** 100% Local Inference (No data leaves your computer)
    """)
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# --- SESSION STATE (CHAT HISTORY) ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! I am your AI Phishing Assistant. Paste any email content here, and I'll analyze it for indicators of phishing or social engineering."
        }
    ]

# Display prior chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- CHAT INPUT & RESPONSE ---
if prompt := st.chat_input("Paste email body or subject line here..."):
    # 1. Display user's pasted message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Run analysis
    with st.spinner("Analyzing email patterns..."):
        result = analyze_email(prompt)

    # 3. Format assistant response
    if result["is_phishing"]:
        verdict = "### 🚨 **Verdict: Phishing Detected**"
        recommendation = "**Action:** Do not click links, do not open attachments, and delete/report the email."
    else:
        verdict = "### ✅ **Verdict: Legitimate / Safe**"
        recommendation = "**Action:** Email appears safe, but always verify sender identity if unexpected."

    kw_text = (
        f"**Flagged Keywords:** {', '.join([f'`{k}`' for k in result['keywords']])}"
        if result["keywords"]
        else "**Flagged Keywords:** None detected"
    )

    response_md = f"""{verdict}

| Metric | Score |
| :--- | :--- |
| **Phishing Probability** | `{result['phish_score']:.2f}%` |
| **Safe Probability** | `{result['safe_score']:.2f}%` |
| **Processed Tokens** | `{result['tokens']}` |

{kw_text}

---
{recommendation}
"""

    # 4. Display and save assistant response
    with st.chat_message("assistant"):
        st.markdown(response_md)

    st.session_state.messages.append({"role": "assistant", "content": response_md})