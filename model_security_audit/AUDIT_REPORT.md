# AI Model & Dependency Security Audit Report

**Project:** Lightweight AI Phishing Detector  
**Model:** `distilbert/distilbert-base-uncased`  
**Date:** August 12, 2026  
**Status:** PASSED  

---

## 1. Model Weight Integrity & Provenance
* **SHA-256 Hash Verification:** Verified local file hash against official Hugging Face repository hashes.
* **Evidence:** See `model_security_audit/model_file_safetensor_checksum.png` and `model_security_audit/model_file_safetensor_checksum_verification.png`.
* **Format Enforcement:** Removed un-trusted legacy binary formats (`pytorch_model.bin`, `tf_model.h5`, `rust_model.ot`).
* **Evidence:** See `model_security_audit/cleanup-legacy-weights.png`.

* **Enforced Weight Format:** `.safetensors` (non-executable binary tensor format).


## 2. Static Model Scanning
* **ModelScan:** Executed `modelscan` against local weight files. Zero malicious opcodes or lambda triggers detected.
* **Fickling:** Analyzed PyTorch pickle bytecodes; confirmed standard PyTorch tensor rebuilding imports without arbitrary code payloads.
* **Evidence:** See `model_security_audit/modelscan_results.png` and `security_audit/fickling_pytorch_model.bin.png`

## 3. Dependency & Supply Chain Security
* **Package Vulnerability Scan:** Executed `pip-audit` against environment dependencies.
* **Code Execution Sandbox:** Verified `trust_remote_code=False` when loading models via Hugging Face Transformers.
* **Evidence:** See `model_security_audit/requirements.txt`