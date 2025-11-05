import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
import joblib

# 1. Load dataset
df = pd.read_csv('data/phishing_dataset.csv', usecols=['URL', 'label'])

# 2. Split data
X_train, X_test, y_train, y_test = train_test_split(df['URL'], df['label'], test_size=0.2, random_state=42)

# 3. Vectorize URLs
vectorizer = TfidfVectorizer(analyzer='char_wb', ngram_range=(3,5))
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# 4. Train model
model = LogisticRegression(max_iter=200)
model.fit(X_train_vec, y_train)

# 5. Evaluate
y_pred = model.predict(X_test_vec)
acc = accuracy_score(y_test, y_pred)
print(f"✅ Model trained successfully with accuracy: {acc*100:.2f}%")

# 6. Save model + vectorizer
joblib.dump(model, 'ml_models/phishing_model.pkl')
joblib.dump(vectorizer, 'ml_models/phishing_vectorizer.pkl')
print("💾 Model and vectorizer saved successfully.")
