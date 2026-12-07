# 🎣 Phishy? — NLP-Based Phishing Email Detection

**Samsung Innovation Campus (SIC) — AI Course Capstone Project**
**Author:** Richa Garg, Rishabh Kanojia · CSE, Maharaja Agrasen Institute of Technology (MAIT), Delhi

> Paste an email → get a 🔴 / 🟡 / 🟢 risk verdict and the warning signs behind it.

### 🚀 [Try the live app → phishy-detector.streamlit.app](https://phishy-detector.streamlit.app/)

![App screenshot](images/app_screenshot.png)

---

## 1. Domain
**Cybersecurity (Email Security)** · Natural Language Processing · Machine Learning

## 2. Problem Statement
Phishing emails trick users into giving away passwords, bank details and OTPs by pretending to come from trusted sources. Most users can't tell them apart from genuine emails. This project uses NLP and Machine Learning to automatically classify an email as **Phishing** or **Legitimate** from its text, and shows a simple risk alert so users can avoid falling for it.

> *What is a way to [detect phishing emails] for [students and non-technical users] who [cannot tell fake emails from real ones], [without needing security expertise], so that [they don't lose their credentials or money]?*

## 3. Design Thinking
| Stage | What was done |
|---|---|
| **Define** | Problem framed with the *Where / Who / What / Without / How* template above. |
| **Discover** | Phishing is the most common entry point for cyber attacks. Existing spam filters work silently and give the user no explanation, so people still click on emails that get through. |
| **Analyze (Persona)** | *Aarav, 20, college student* — uses Gmail on his phone for college, internships and online shopping; values speed; hates "tech jargon"; once nearly entered his password on a fake "account suspended" page. **Want:** a 2-second way to check a suspicious email. |
| **Ideate & Prototype** | Ideas: browser extension, chatbot, web checker. Chosen: a **web app with a traffic-light verdict** (inspired by the *EYELIKE* traffic-light triage case in the course) plus plain-English warning signs. |
| **Test** | Model evaluated on 2,298 hidden emails and on hand-written new examples; the app was tested with real-style phishing and normal emails. |

## 4. Dataset
Public research collection of real emails — [rokibulroni/Phishing-Email-Dataset](https://github.com/rokibulroni/Phishing-Email-Dataset) (curated by Champa et al., IEEE ICMI 2024).

| Source | Type | Emails used |
|---|---|---|
| Nazario phishing corpus | Phishing (1) | 1,565 |
| Nigerian Fraud ("419" scams) | Phishing (1) | 3,332 |
| SpamAssassin — ham only | Legitimate (0) | 4,091 |
| Enron — ham only (random sample) | Legitimate (0) | 2,500 |
| **Total** | | **11,488** (4,897 phishing · 6,591 legitimate) |

Spam (advertising) was removed because spam ≠ phishing. Two sources on each side prevent the model from learning one source's writing style.

## 5. Methodology (CRISP-DM)
```
Business Understanding → Data Understanding (EDA + Statistics) → Data Preparation (cleaning, TF-IDF)
→ Modelling (5 ML models + LSTM) → Evaluation (precision / recall / F1) → Deployment (Streamlit app)
```

### 5.1 Exploratory Data Analysis
![EDA](images/eda_features.png)
- Phishing emails are **longer** (median 344 vs 159 words) and use far more **money** and **urgency** words.
- **Having a link is not a phishing signal on its own** — legitimate emails (mailing lists) contain links slightly more often (57.6% vs 52.5%). A simple "flag all links" rule would fail.

![Word clouds](images/wordclouds.png)

### 5.2 Statistical Hypothesis Testing (α = 0.05)
| Test | H₀ | Result |
|---|---|---|
| Mann–Whitney U (email length) | phishing and legit lengths are the same | p ≈ 2×10⁻¹⁹⁹ → **reject**: phishing emails are longer |
| Chi-square (link presence vs class) | link presence is independent of class | p ≈ 8×10⁻⁸ → **reject**, but the effect is small and in the opposite direction |

### 5.3 Data Preparation
1. Combine subject + body, lowercase, strip HTML.
2. Replace URLs → `urltoken`, email addresses → `emailtoken`, numbers → `numtoken`.
3. **Data-leakage check:** removed "dataset fingerprint" words that identify the *source* rather than phishing (e.g. *enron*, *vince*, *kaminski*, *ilug*, *spamassassin*, *utf*).
4. 80/20 stratified train-test split → **TF-IDF** (unigrams + bigrams, 20,000 features).

### 5.4 Models & Results (hidden test set, 2,298 emails)
| Model | Accuracy | Precision | Recall | F1-score |
|---|---|---|---|---|
| **Linear SVM** | **0.995** | **0.997** | **0.991** | **0.994** |
| Logistic Regression ✅ *deployed* | 0.993 | 0.994 | 0.989 | 0.991 |
| Voting Ensemble (NB + LR + RF) | 0.991 | 0.996 | 0.983 | 0.989 |
| Random Forest | 0.987 | 0.985 | 0.986 | 0.985 |
| Multinomial Naive Bayes | 0.987 | 0.994 | 0.976 | 0.985 |
| LSTM (deep learning)* | ~0.96 | ~0.96 | ~0.95 | ~0.95 |

\*LSTM scores vary slightly between runs (random weight initialisation).

![Model comparison](images/model_comparison.png)

- **Recall** matters most: a missed phishing email can cost a password or money, while a false alarm costs only a second look.
- **Logistic Regression** is deployed: nearly the same F1 as the SVM, but it outputs a **probability**, which the traffic-light thresholds need.
- The **LSTM** was worse and much slower to train on ~9k emails, so classical ML was the better choice here.

![Confusion matrix](images/confusion_matrix.png)

### 5.5 Explainability — what the model looks for
![Top words](images/top_words.png)

Phishing signals: *account, dear, click, bank, money, kindly, payment, funds, urgent, details*. Legitimate signals: *meeting, think, questions, week, group, wrote*.

## 6. Deployment — the app
`app.py` is a **Streamlit** web app:
- 🔴 **High risk** (≥ 70% phishing probability), 🟡 **Suspicious** (40–70%), 🟢 **Looks safe** (< 40%)
- Lists the **warning signs** found: links, raw-IP links, URL shorteners, urgency language, requests for passwords or OTPs, money or prize mentions, generic greetings.

## 7. How to Run
**Live demo:** https://phishy-detector.streamlit.app/ (deployed on Streamlit Community Cloud)

**Run locally:**
```bash
git clone https://github.com/richa23garg/phishy-.git
cd phishy-
pip install -r requirements.txt
streamlit run app.py
```
`requirements.txt` holds only what the app needs. The notebook also uses matplotlib, seaborn, scipy, wordcloud and tensorflow (all preinstalled on Google Colab).

To retrain, open `Phishy_Capstone.ipynb` in Google Colab and click **Runtime → Run all**. The notebook downloads the dataset itself.

## 8. Project Structure
```
phishy-/
├── Phishy_Capstone.ipynb   # data → EDA → statistics → models → evaluation → saved model
├── app.py                  # Streamlit web app
├── model/phishy_model.joblib
├── images/                 # charts used in this README
├── requirements.txt
└── README.md
```

## 9. Limitations & Future Scope
- The phishing data is older (Nazario, 419 scams). Modern Indian scams (UPI, KYC, courier) may look different.
- Genuine transactional emails (order or shipping notices) are rare in the training data, so they can score 🟡.
- Only the email **text** is analysed, not sender headers, attachments or the real destination of links.
- **Next steps:** add recent Indian phishing samples, analyse URLs and headers, try transformer models (DistilBERT), and package the app as a Gmail browser extension.

## 10. Tech Stack
Python · pandas · NumPy · Matplotlib · Seaborn · SciPy · scikit-learn · TensorFlow/Keras · WordCloud · Streamlit · Google Colab
