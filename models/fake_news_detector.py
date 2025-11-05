# ml/fake_news_detector.py
import joblib
pipe = joblib.load('models/fake_news_pipeline.pkl')

def predict_fake_news(text: str):
    text = str(text).strip()
    if not text:
        return {'error': 'Empty text'}
    prob = pipe.predict_proba([text])[0][1]  # prob of label=1 (fake)
    label = 'Fake' if prob >= 0.5 else 'Real'
    confidence = round(prob*100, 2) if label=='Fake' else round((1-prob)*100, 2)
    return {'label': label, 'confidence': confidence, 'text': text}
