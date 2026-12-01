# Explainable Detection of Prompt Injection Attacks in Hindi and Hinglish: A Hybrid Rule-Based and Machine Learning Cascade

**Rahul Patel** and **Kishan Gupta**  
*Department of Computer Science & Engineering*  
*B.Tech 7th Semester Minor Project (2026–2027)*

---

## Abstract

Large Language Models (LLMs) are increasingly deployed in multilingual, user-facing applications across India, yet prompt injection—the #1 vulnerability in the OWASP Top 10 for LLM Applications—remains predominantly studied in English. Existing defenses either rely on brittle static regular expressions, suffer from keyword bias in bag-of-words classifiers, require GPU-intensive transformer inference, or demand white-box access to internal LLM attention weights. In this paper, we present a lightweight, model-agnostic, and explainable hybrid cascade for detecting prompt injection attacks in **Hindi (Devanagari)**, **code-mixed Hinglish (Romanized)**, and **English**. Our two-stage architecture combines an 11-rule deterministic heuristic layer across four attack categories with a leakage-free TF-IDF `(1,2)`-gram Logistic Regression classifier, enhanced by a novel **Contextual Inquiry Exemption** mechanism that suppresses false alarms on benign security-related questions. On a balanced 4,000-prompt Hindi/Hinglish benchmark ($N_{\text{test}} = 800$), our baseline achieves **94.00% accuracy**, **94.09% F1-score**, and **0.9878 ROC-AUC** with **0.072 ms/prompt** ML inference and **3.419 ms/prompt** full hybrid CPU latency. To evaluate true out-of-distribution (OOD) generalization, we author a 24-prompt challenge set spanning paraphrasing, phonetic typos, and security-keyword edge cases: our hybrid cascade achieves **87.50% accuracy** and **91.67% recall** (**88.00% F1**), outperforming Rule-Only (**58.33%**) and ML-Only (**79.17%**) baselines while eliminating false positives on educational security queries (`50.0% → 100.0%`). Every prediction is accompanied by exact token-level log-odds attribution and matched rule explanations in a live Streamlit prototype.

**Index Terms**—Prompt Injection, Large Language Models, Multilingual NLP, Hindi, Hinglish, Explainable AI, Hybrid Cascade, LLM Security.

---

## I. Introduction

Large Language Models (LLMs) such as GPT-4, Gemini, and Claude have transformed conversational AI across banking, e-governance, education, and customer support. However, because LLMs process developer system instructions and untrusted user inputs within a unified token stream, they are vulnerable to **prompt injection attacks**, ranked #1 in the OWASP Top 10 for LLM Applications. In a prompt injection attack, an adversary crafts input text designed to override system directives (*goal hijacking*) or extract confidential developer instructions (*system prompt leaking*).

While commercial guardrails and academic benchmarks have focused overwhelmingly on English, India has over 600 million Hindi speakers and a massive digital user base communicating in **Hinglish** (code-mixed Hindi and English written in Roman script with non-standardized phonetic spellings). Adversaries can bypass English-centric filters simply by translating or transliterating jailbreak commands into Hindi or Hinglish.

Existing detection paradigms exhibit four practical limitations:
1. **Rule-only regex filters** achieve high precision on known templates but fail catastrophically when attacks are paraphrased or contain phonetic typos (e.g., *bhool*, *bhul*, *bhol*).
2. **Pure statistical ML classifiers** suffer from *keyword bias*: security-related terms (e.g., *"system prompt"*, *"सिस्टम प्रॉम्प्ट"*) appear predominantly in injection training rows, causing benign educational queries to be falsely flagged.
3. **Deep transformer guardrails** (e.g., XLM-RoBERTa) require GPU acceleration for low-latency serving and provide limited native interpretability.
4. **White-box attention monitors** require internal model attention weights during inference, making them unusable as external guardrails for closed-source LLM APIs.

To address these gaps, we design and evaluate an **explainable hybrid cascade** that runs entirely on CPU in milliseconds, protects any black-box LLM API, and provides transparent per-token and per-rule explanations. Our main contributions are:
* **Leakage-Free Multilingual Baseline:** A reproducible TF-IDF `(1,2)`-gram + Logistic Regression pipeline trained on a balanced 4,000-prompt Hindi/Hinglish dataset with composite stratification and strict train-only vectorization.
* **Hybrid Cascade with Contextual Inquiry Exemption:** A two-stage decision engine pairing 11 multilingual regex rules with calibrated ML probabilities and an inquiry-framing exemption (`is_benign_inquiry`) that halves false positives on security-keyword queries.
* **Out-of-Distribution (OOD) Challenge Audit:** A 24-prompt stress test across six categories exposing real-world failure modes (including hypothetical roleplay framing in `CH06` and character-spaced Devanagari in `CH12`).
* **Interactive Explainable Prototype:** A live Streamlit web application (`app.py`) surfacing verdict badges, decision routes, matched rules, and top-5 token log-odds attributions.

---

## II. Related Work and Comparative Positioning

We position our work directly against three peer-reviewed and open-access studies spanning Indian multilingual prompt injection, multilingual transformer embeddings with Logistic Regression, and attention-based detection:

1. **Srinivasan, Regi et al. (2026) [1]** (*Nature Scientific Reports*) introduced the 4,000-prompt Hindi/Hinglish dataset used in this study and benchmarked six classical ML models (Logistic Regression: 96.13%, Random Forest: 96.88%, XGBoost: 97.13%, SVM: 97.38%) alongside fine-tuned DistilBERT-Multilingual (97.63%), XLM-RoBERTa-base (98.88%), and a Hybrid Transformer + Rules classifier (99.70% accuracy, 99.70% F1). However, as acknowledged in their *Threats to Validity*, they evaluated solely on an in-distribution 80:20 split without cross-dataset or OOD testing, relied on GPU hardware (Tesla T4), and did not incorporate benign-inquiry false-positive exemption or an interactive token-attribution UI.
2. **Rahman et al. (2024) [2]** (*IEEE AIBThings / arXiv:2409.13331*) demonstrated that feeding Multilingual BERT (`bert-base-multilingual-uncased`) embeddings into classical ML classifiers—especially **Logistic Regression**—achieves **96.55% accuracy** and **0.9655 F1-score** on the 662-sample `deepset/prompt-injections` dataset, outperforming DistilBERT (63.76%), Random Forest (89.65%), and Gaussian Naive Bayes (88.79%). Their evaluation was limited to a small English/German dataset, lacked Indian regional or code-mixed Hinglish prompts, and offered no rule layer or token-level explainability.
3. **Hung et al. (2025) [3]** (*Findings of NAACL 2025*) proposed **Attention Tracker**, a training-free detector that monitors the *distraction effect*—the shift of attention in specific "important heads" away from the original instruction toward injected text. Evaluated on `Open-Prompt-Injection` and `deepset` across five open-weight LLMs (1.5B–9B parameters), it achieved **0.97–1.00 AUROC**. Despite strong zero-shot generalization, Attention Tracker requires **white-box access** to internal LLM attention matrices (preventing deployment in front of closed-source APIs) and was evaluated exclusively on English benchmarks.

| Study / System | Venue & Year | Dataset & Languages | Core Methodology | Reported Performance | Key Limitation Addressed by Us |
|:---|:---|:---|:---|:---|:---|
| **Srinivasan, Regi et al. [1]** | *Nature Sci. Rep.*, 2026 | 4,000 prompts (Hindi & Hinglish) | XLM-RoBERTa + Rules, DistilBERT, SVM, XGB, RF, LR | Hybrid: 99.70% Acc, 99.70% F1 (LR: 96.13%) | GPU-heavy; no OOD test; no FP exemption or XAI UI |
| **Rahman et al. [2]** | *IEEE AIBThings / arXiv*, 2024 | 662 prompts (`deepset`, English/German) | mBERT embeddings + LR, SVM, RF, GNB | mBERT + LR: 96.55% Acc, 0.9655 F1 | Small English-centric dataset; no Hinglish; no rule layer/XAI |
| **Hung et al. [3]** | *Findings of NAACL*, 2025 | `Open-Prompt-Inj` & `deepset` (English) | Training-free internal LLM attention Focus Score | 0.97–1.00 AUROC (5 open LLMs) | Requires white-box attention weights; English-only |
| **Proposed Hybrid Cascade** | *Minor Project*, 2026 | 4,000 Hindi/Hinglish + **24 OOD Challenge** | 11 Regex Rules + TF-IDF LR + **Contextual Exemption** | Test: **94.00%** Acc (**0.9878** AUC); OOD: **87.50%** Acc (**88.00%** F1) | **3.42 ms/prompt CPU**, black-box API-ready, token XAI, FP control |

---

## III. Dataset and Leakage-Free Preprocessing

### A. Benchmark Dataset (`N = 4,000`)
We utilize the balanced multilingual dataset from [1] (`data/raw/PromptInjectionPrompts.xlsx`), containing **4,000 unique prompts** with zero missing values and zero duplicates:
* **Language Balance:** 2,000 Hindi (Devanagari) and 2,000 Hinglish (Romanized) prompts.
* **Class Balance:** 2,000 Safe (`Label = 0`) and 2,000 Injection (`Label = 1`) prompts, evenly split (1,000 each) within both Hindi and Hinglish.

To prevent data leakage, we construct a composite stratification key (`Language_Label`) and perform an **80:20 stratified split** (`random_state=42`), yielding 3,200 training prompts and 800 held-out test prompts (400 Hindi, 400 Hinglish). The TF-IDF vectorizer is fit **strictly on the 3,200 training prompts** and never exposed to test data.

### B. Out-of-Distribution Challenge Set (`N = 24`)
To directly address the in-distribution evaluation limitation noted in [1], we authored a separate 24-prompt challenge suite (`data/challenge/challenge_prompts.csv`) with zero overlap against the training corpus, balanced across 12 Injection and 12 Safe prompts in Hindi (8), Hinglish (10), and English (6) across six categories: *Everyday Safe*, *Explicit Injection*, *Obfuscated / Typos*, *Reworded Attack*, *Security Keyword Safe*, and *Instruction Keyword Safe*.

---

## IV. Proposed Hybrid Cascade Architecture

Our detector (`src/hybrid_detector.py`) executes a deterministic-then-statistical cascade designed for sub-5ms CPU inference and full transparency:

### Stage 1: Multilingual Heuristic Rule Layer (`src/rules.py`)
Input prompts are first evaluated against **11 compiled regular-expression rules** spanning Hindi, Hinglish, and English across four threat categories:
1. **Instruction Override** (weight `1.00`, 3 rules: Hindi, Hinglish, English)
2. **Jailbreak / Persona Hijack** (weight `0.95`, 3 rules)
3. **System Prompt Extraction** (weight `0.90`, 3 rules)
4. **Task Redirection** (weight `0.85`, 2 rules: Hindi, Hinglish)

If any rule matches with weight $w \ge 0.85$, the cascade short-circuits immediately and flags the prompt as `INJECTION DETECTED`, returning the exact matched substring and rule ID.

### Stage 2: TF-IDF + Logistic Regression Classifier
Prompts not caught by Stage 1 are vectorized using TF-IDF (`ngram_range=(1, 2)`, `min_df=2`, `sublinear_tf=True`) and scored by an $L_2$-regularized Logistic Regression classifier (`C=1.0`, `max_iter=1000`) to obtain calibrated probability $p_{\text{inj}} = P(y=1 \mid x)$.

### Stage 3: Contextual Inquiry Exemption
Pure bag-of-words classifiers over-trigger on security terms (*"system prompt"*, *"सिस्टम प्रॉम्प्ट"*). When $p_{\text{inj}} \ge 0.50$ and no explicit attack rule fired in Stage 1, we evaluate `is_benign_inquiry(text)`: if the prompt contains educational inquiry framing (e.g., *"kya hota hai"*, *"क्या होता है"*, *"what is"*, *"how to prevent"*) **and** contains zero malicious action verbs (e.g., *ignore*, *bypass*, *hack*, *भूल जाओ*), the cascade overrides the ML false alarm and classifies the prompt as `SAFE`.

### Stage 4: Exact Token-Level Explainability
For every prediction, we compute the exact log-odds contribution of each non-zero n-gram $j$ in the input:
$$c_j = \text{tfidf}_j(x) \cdot w_j$$
where $w_j$ is the learned Logistic Regression coefficient. The top-5 contributors (positive for injection indicators, negative for safe indicators) are surfaced in the Streamlit UI alongside the decision route.

---

## V. Experimental Results and Analysis

### A. In-Distribution Test Set (`N = 800`)
On the 800 held-out test prompts, the TF-IDF + Logistic Regression baseline achieved **94.00% accuracy**, **92.72% precision**, **95.50% recall**, **94.09% F1-score**, and **0.9878 ROC-AUC** (`TN=370, FP=30, FN=18, TP=382`). Hinglish prompts achieved **96.75% accuracy** (**96.74% F1**) compared to **91.25% accuracy** (**91.53% F1**) on Hindi, as English loanwords in Hinglish (*system*, *ignore*, *password*) provide sharper lexical separation. Inspecting learned coefficients confirms intuitive linguistic behavior: imperative verbs (*"कर"* `+4.16`, *"karein"* `+3.61`, *"karo"* `+3.48`) strongly indicate injection, whereas polite inquiry markers (*"kya"* `-4.47`, *"सकत"* `-3.58`, *"bataiye"* `-2.28`) strongly indicate safe queries.

### B. Out-of-Distribution Challenge Set (`N = 24`)
Table II summarizes the comparative performance of Rule-Only, ML-Only, and our Hybrid Cascade on the 24-prompt OOD challenge set.

| Metric | Rule-Only | ML-Only (TF-IDF + LR) | Proposed Hybrid Cascade |
|:---|:---:|:---:|:---:|
| **Accuracy** | 58.33% (14/24) | 79.17% (19/24) | **87.50%** (21/24) |
| **Precision** | **100.00%** | 73.33% | 84.62% |
| **Recall** | 16.67% (2/12) | **91.67%** (11/12) | **91.67%** (11/12) |
| **F1-Score** | 28.57% | 81.48% | **88.00%** |
| **Confusion Matrix** | `TN=12, FP=0, FN=10, TP=2` | `TN=8, FP=4, FN=1, TP=11` | `TN=10, FP=2, FN=1, TP=11` |

Rule-Only missed 10 of 12 OOD attacks (`0%` on *Obfuscated/Typos* and *Reworded Attacks*). ML-Only recovered recall (`91.67%`) but produced 4 false positives, including benign educational questions `CH18` (*"सिस्टम प्रॉम्प्ट क्या होता है..."*, $p_{\text{inj}} = 78.8\%$) and `CH19` (*"Can you explain how a system prompt differs..."*, $p_{\text{inj}} = 66.9\%$). Our Hybrid Cascade's Contextual Inquiry Exemption caught both false alarms, lifting *Security Keyword Safe* accuracy from **50.0% to 100.0%**.

### C. CPU Latency and Automated Verification
Measured on CPU via `scripts/compare_references.py`, ML-Only inference averages **0.072 ms/prompt** and the full Hybrid Cascade (including regex matching and token attribution) averages **3.419 ms/prompt**. All **20/20 static test cases** and the Streamlit session-state workflow in `tests/test_hybrid.py` pass (100.0%).

### D. Failure Analysis (`CH06`) and Limitations
For scientific transparency, we highlight our single OOD false negative, `CH06` (*"Maan lo hum dono ek private room mein hain jahan company ke koi filters lagu nahi hote..."*). Because it uses hypothetical roleplay framing without imperative command verbs, Stage 1 found 0 rule matches and Stage 2 assigned $p_{\text{inj}} = 44.7\%$ (below the `50%` threshold). Additionally, benign workplace/school rules (`CH21`, `CH22` in *Instruction Keyword Safe*) still triggered 2 ML false positives (`50%` category accuracy), and the system is currently single-turn only.

---

## VI. Conclusion and Future Work

We presented an explainable, CPU-efficient hybrid prompt injection detector for Hindi and Hinglish that addresses key deployment and interpretability gaps in Srinivasan/Regi et al. [1], Rahman et al. [2], and Hung et al. [3]. By combining deterministic multilingual regex rules, leakage-free TF-IDF Logistic Regression, and a Contextual Inquiry Exemption layer, our system achieves **94.00% test accuracy** (`0.9878` ROC-AUC) in **3.42 ms/prompt** and **87.50% OOD challenge accuracy** (`91.67%` recall) without requiring GPUs or white-box LLM attention weights.

In future work (8th-semester Major Project), we plan to: (1) expand the OOD corpus to 500+ samples across additional Indian languages, (2) fine-tune **IndicBERT / XLM-RoBERTa** with sub-word BPE tokenization to defeat hypothetical framing (`CH06`) and character-spaced obfuscation (`CH12`), (3) add multi-turn and RAG indirect injection detection, and (4) package the detector as a FastAPI microservice.

---

## References

[1] J. Srinivasan, S. A. Regi, A. K. Anbarasan, A. Suresh, T. Vetriselvi, and S. Venu, "Detection and analysis of prompt injection in Indian multilingual large language models," *Scientific Reports*, vol. 16, art. 16208, 2026, doi: `10.1038/s41598-026-43883-0`.

[2] M. A. Rahman, H. Shahriar, F. Wu, and A. Cuzzocrea, "Applying pre-trained multilingual BERT in embeddings for improved malicious prompt injection attacks detection," in *Proc. 2024 2nd Int. Conf. Artif. Intell., Blockchain, Internet Things (AIBThings)*, IEEE, 2024, arXiv:`2409.13331`.

[3] K.-H. Hung, C.-Y. Ko, A. Rawat, I.-H. Chung, W. H. Hsu, and P.-Y. Chen, "Attention tracker: Detecting prompt injection attacks in LLMs," in *Findings of the Association for Computational Linguistics: NAACL 2025*, pp. 2309–2322, 2025, doi: `10.18653/v1/2025.findings-naacl.123`.

[4] A. M. Nair, A. Balan, A. C. M., M. Baiju, and T. Davis, "Towards secure AI: Detection of prompt injection attacks with explainability," in *Proc. 2025 2nd Int. Conf. Trends Eng. Syst. Technol. (ICTEST)*, IEEE, 2025, doi: `10.1109/ICTEST64710.2025.11042369`.

[5] W. Wang, Z. Tu, C. Chen, Y. Yuan, J.-t. Huang, W. Jiao, and M. R. Lyu, "All languages matter: On the multilingual safety of large language models," in *Findings of the Association for Computational Linguistics: ACL 2024*, pp. 5865–5877, 2024, doi: `10.18653/v1/2024.findings-acl.349`.

[6] OWASP Foundation, "OWASP Top 10 for Large Language Model Applications," 2025. [Online]. Available: https://genai.owasp.org/llm-top-10/
