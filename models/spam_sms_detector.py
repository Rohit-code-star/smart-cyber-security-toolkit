import joblib

# Load model and vectorizer
model = joblib.load('models/spam_sms_model.pkl')
vectorizer = joblib.load('models/spam_sms_vectorizer.pkl')

def predict_spam_sms(message):
    if not message.strip():
        return {"label": "Invalid input", "confidence": 0.0}

    X = vectorizer.transform([message])
    proba = model.predict_proba(X)[0][1]
    label = "Spam 🚫" if proba > 0.5 else "Not Spam ✅"
    confidence = round(proba * 100, 2)
    return {"label": label, "confidence": confidence, "message": message}
