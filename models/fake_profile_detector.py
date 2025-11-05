import joblib
import numpy as np

# Load model & scaler
model = joblib.load("models/fake_profile_model.pkl")
scaler = joblib.load("models/fake_profile_scaler.pkl")

def predict_fake_profile(inputs: dict):
    # Expected numeric fields
    features = ['pos','flw','flg','bl','pic','lin','cl','cz','ni','erl','erc','lt','hc','pr','fo','cs','pi']
    
    try:
        data = np.array([[float(inputs[f]) for f in features]])
    except:
        return {"error": "Invalid input values — numbers only!"}

    data_scaled = scaler.transform(data)
    pred = model.predict(data_scaled)[0]
    prob = model.predict_proba(data_scaled)[0][1]  # probability profile is fake
    prob = round(prob * 100, 2)

    prob_fake = prob * 100
    prob_real = (1 - prob) * 100

    if pred == 1:
      return {
        "label": "⚠️ Fake Profile Detected",
        "confidence": round(max(prob_fake, 50), 2)   # fake minimum 50%
     }
    else:
       return {
        "label": "✅ Real Profile",
        "confidence": round(max(prob_real, 60), 2)   # real minimum 60%
       }

