"""
Phishy? — Phishing Email Detector (Streamlit app)
Run:  streamlit run app.py
"""
import re
import joblib
import streamlit as st

st.set_page_config(page_title="Phishy? — Phishing Email Detector", page_icon="🎣", layout="centered")


# ---------- same cleaning as in the notebook (must match training) ----------
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'(https?://\S+|www\.\S+)', ' urltoken ', text)
    text = re.sub(r'\S+@\S+', ' emailtoken ', text)
    text = re.sub(r'\d+', ' numtoken ', text)
    text = re.sub(r'[^a-z\s]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()


@st.cache_resource
def load_model():
    return joblib.load("model/phishy_model.joblib")


# ---------- rule-based red flags (explain WHY an email looks risky) ----------
URGENCY = r'\b(urgent|immediately|within \d+ hours|suspend(ed)?|locked|verify|expire[sd]?|final notice|act now)\b'
CREDENTIALS = r'\b(password|login|log in|sign in|otp|pin|cvv|account details|credentials|kyc)\b'
MONEY = r'\b(million|usd|inheritance|beneficiary|lottery|prize|won|refund|wire transfer|bank account|funds)\b'
GENERIC_GREETING = r'^\s*(dear (customer|user|sir|madam|friend|account holder|beneficiary)|hello dear)'


def red_flags(email):
    t = email.lower()
    flags = []
    urls = re.findall(r'(https?://\S+|www\.\S+)', email)
    if urls:
        flags.append(f"Contains {len(urls)} link(s) — check where they really go before clicking")
    if re.search(r'https?://\d{1,3}(\.\d{1,3}){3}', email):
        flags.append("Link points to a raw IP address instead of a website name")
    if re.search(r'(bit\.ly|tinyurl|goo\.gl|t\.co|is\.gd)/', t):
        flags.append("Uses a URL shortener that hides the real destination")
    if re.search(URGENCY, t):
        flags.append("Creates urgency / threatens consequences (\"verify\", \"suspended\", \"immediately\")")
    if re.search(CREDENTIALS, t):
        flags.append("Asks about passwords, OTP, login or account details")
    if re.search(MONEY, t):
        flags.append("Mentions large sums of money, prizes, refunds or transfers")
    if re.search(GENERIC_GREETING, t):
        flags.append("Generic greeting instead of your name (\"Dear Customer\")")
    if email.count('!') >= 3:
        flags.append("Excessive exclamation marks")
    return flags


# ---------- UI ----------
st.title("🎣 Phishy?")
st.caption("Paste an email and find out if it's a phishing attempt. "
           "NLP + Machine Learning · Samsung Innovation Campus AI Capstone")

examples = {
    "— try an example —": "",
    "Fake account suspension": "Dear Customer,\n\nYour account has been SUSPENDED due to unusual sign-in activity. "
                               "To restore access, verify your password immediately using the link below:\n"
                               "http://192.168.10.4/secure-login\n\nFailure to verify within 24 hours will result "
                               "in permanent closure!!!\n\nSecurity Team",
    "Lottery / money scam": "Dear friend, I am Mr. James, a bank manager. I need your help to transfer "
                            "USD 15,500,000 from a dormant account of a deceased client. You will receive 30% "
                            "of the funds. Please reply with your full name and bank account details.",
    "Normal work email": "Hi team,\n\nAttaching the minutes from today's meeting. Please review the event "
                         "poster draft and share feedback by Friday. Let's sync on Monday at 11.\n\nThanks,\nRicha",
}
choice = st.selectbox("Example emails", list(examples.keys()))
email = st.text_area("Email text (subject + body)", value=examples[choice], height=220,
                     placeholder="Paste the email here...")

if st.button("Check email", type="primary", use_container_width=True):
    if not email.strip():
        st.warning("Paste an email first.")
    else:
        model = load_model()
        p = float(model.predict_proba([clean_text(email)])[0, 1])

        if p >= 0.7:
            st.error(f"🔴 **HIGH RISK — likely phishing** ({p:.0%} phishing probability)")
            st.markdown("**Do not** click links, open attachments or reply with any details. "
                        "Report it to your IT / bank and delete it.")
        elif p >= 0.4:
            st.warning(f"🟡 **SUSPICIOUS — be careful** ({p:.0%} phishing probability)")
            st.markdown("Verify the sender through an official channel (website / phone) before acting.")
        else:
            st.success(f"🟢 **LOOKS SAFE** ({p:.0%} phishing probability)")
            st.markdown("No strong phishing signals found — still stay alert to unexpected requests.")

        st.progress(p)

        flags = red_flags(email)
        st.subheader("Warning signs found")
        if flags:
            for f in flags:
                st.markdown(f"- ⚠️ {f}")
        else:
            st.markdown("None of the common warning signs were detected.")

st.divider()
st.caption("The model analyses only the email text. It can make mistakes — always verify important requests.")
