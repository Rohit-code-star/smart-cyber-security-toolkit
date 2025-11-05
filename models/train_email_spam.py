import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle

# Load dataset
df = pd.read_csv('data/email_spam.csv', encoding='latin1', on_bad_lines='skip')

# Rename important columns
df = df[['v1', 'v2']]
df.columns = ['label', 'message']

# Map spam/ham to 1/0
df['label'] = df['label'].map({'spam': 1, 'ham': 0, 'SPAM': 1, 'HAM': 0})

# Split data
X_train, X_test, y_train, y_test = train_test_split(df['message'], df['label'], test_size=0.2, random_state=42)

# Vectorize text
vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# Train model
model = MultinomialNB()
model.fit(X_train_vec, y_train)

# Evaluate
acc = model.score(X_test_vec, y_test) * 100
print(f"✅ Email spam model trained successfully with accuracy: {acc:.2f}%")

# Save model and vectorizer
with open('ml_models/email_spam_model.pkl', 'wb') as f:
    pickle.dump(model, f)
with open('ml_models/email_vectorizer.pkl', 'wb') as f:
    pickle.dump(vectorizer, f)

print("💾 Model and vectorizer saved successfully.")
