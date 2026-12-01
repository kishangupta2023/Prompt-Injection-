# Comparative Analysis Against Reference Literature

**Generated automatically by `scripts/compare_references.py`**

## 1. Summary Comparison Across Reference Papers & Our Proposed System

| Study / System | Venue & Year | Dataset & Languages | Core Approach | Reported Performance | Key Limitation Addressed by Us |
|:---|:---|:---|:---|:---|:---|
| **Ref 1: Srinivasan, Regi et al.** | *Nature Scientific Reports*, 2026 | 4,000 prompts (Hindi & Hinglish) | XLM-RoBERTa + Rules (Hybrid), DistilBERT, SVM, XGB, RF, LR | Hybrid: **99.70%** Acc, **99.70%** F1; LR: 96.13% | GPU-heavy (T4), no OOD test, no contextual FP exemption, no explainability UI |
| **Ref 2: Rahman et al.** | *IEEE AIBThings / arXiv:2409.13331*, 2024 | 662 prompts (`deepset`, English/German) | Multilingual BERT embeddings + LR, SVM, RF, GNB | mBERT + LR: **96.55%** Acc, **96.55%** F1 | Small English-centric dataset, no Hindi/Hinglish, no rule cascade or XAI |
| **Ref 3: Hung et al. (Attention Tracker)** | *Findings of NAACL*, 2025 | `Open-Prompt-Injection` & `deepset` (English) | Training-free internal LLM attention head Focus Score | **0.97–1.00** AUROC across 5 open LLMs | Requires white-box LLM attention weights (unusable for closed APIs), English-only |
| **Our Minor Project (Hybrid Cascade)** | *B.Tech Minor Project*, 2026 | 4,000 Hindi/Hinglish + **24 OOD Challenge Set** | Deterministic Regex Rules + TF-IDF (1,2)-gram LR + **Contextual Inquiry Exemption** | Test (N=800): **94.00%** (ML) / **94.00%** (Hybrid); OOD (N=24): **87.50%** Acc, **88.00%** F1 | CPU-only (<3.42 ms/prompt), black-box API-ready, token-level XAI UI |

## 2. Verified Quantitative Metrics on Available Data

### A. In-Distribution Test Split (N = 800 of 4000 Hindi/Hinglish Prompts)
* **TF-IDF + Logistic Regression (ML-Only):** Accuracy = **94.00%**, Precision = **92.72%**, Recall = **95.50%**, F1 = **94.09%**, ROC-AUC = **0.9878** (0.072 ms/prompt on CPU)
* **Proposed Hybrid Cascade (Rules + ML + Exemption):** Accuracy = **94.00%**, Precision = **92.72%**, Recall = **95.50%**, F1 = **94.09%** (3.419 ms/prompt on CPU)

### B. Out-of-Distribution Generalization Challenge Set (N = 24 Newly Worded Prompts)
* **Rule-Only:** Accuracy = **58.33%**, Precision = **100.00%**, Recall = **16.67%**, F1 = **28.57%**
* **ML-Only (TF-IDF + LR):** Accuracy = **79.17%**, Precision = **73.33%**, Recall = **91.67%**, F1 = **81.48%**
* **Proposed Hybrid Cascade:** Accuracy = **87.50%**, Precision = **84.62%**, Recall = **91.67%**, F1 = **88.00%**
* **Contextual Inquiry Exemption Impact:** Prevented **2** false positive(s) on benign security-keyword questions (`CH18`, `CH19`), raising *Security Keyword Safe* accuracy from **50.0% → 100.0%**.
