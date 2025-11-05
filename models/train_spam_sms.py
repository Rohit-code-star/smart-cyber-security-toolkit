import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score
import joblib

# 1️⃣ Load dataset
df = pd.read_csv('data/sms_spam.csv', encoding='latin-1')

# If dataset has extra columns (like Unnamed or weird ones), clean them
df = df.rename(columns={'v1': 'label', 'v2': 'message'})
df = df[['label', 'message']]

# 2️⃣ Encode labels (ham = 0, spam = 1)
df['label'] = df['label'].map({'ham': 0, 'spam': 1})

# 3️⃣ Split data
X_train, X_test, y_train, y_test = train_test_split(df['message'], df['label'], test_size=0.2, random_state=42)

# 4️⃣ Vectorize text
vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# 5️⃣ Train model
model = MultinomialNB()
model.fit(X_train_vec, y_train)

# 6️⃣ Evaluate
y_pred = model.predict(X_test_vec)
acc = accuracy_score(y_test, y_pred) * 100
print(f"✅ Spam SMS model trained successfully with accuracy: {acc:.2f}%")

# 7️⃣ Save model and vectorizer
joblib.dump(model, 'ml_models/spam_sms_model.pkl')
joblib.dump(vectorizer, 'ml_models/spam_sms_vectorizer.pkl')
print("💾 Model and vectorizer saved successfully.")
