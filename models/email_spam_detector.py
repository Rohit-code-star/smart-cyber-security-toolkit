import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer

# Load model & vectorizer
_model = pickle.load(open("models/email_spam_model.pkl", "rb"))
_vectorizer = pickle.load(open("models/email_vectorizer.pkl", "rb"))

def predict_email_spam(message: str):
    if not message.strip():
        return {"error": "Empty email message"}

    X = _vectorizer.transform([message])
    pred = _model.predict(X)[0]
    prob = _model.predict_proba(X)[0][pred]
    label = "Spam ❌" if pred == 1 else "Not Spam ✅"
    confidence = round(prob * 100, 2)
    return {"label": label, "confidence": confidence, "message": message}
