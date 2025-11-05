# ml/train_fake_news.py
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report
import joblib
import os

os.makedirs('ml_models', exist_ok=True)

df = pd.read_csv('data/fake_news.csv')  # produced above
df = df.dropna(subset=['text','label'])
df['label_num'] = df['label'].map({'real':0, 'fake':1})  # 1 = fake

X = df['text']
y = df['label_num']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

pipe = Pipeline([
    ('tfidf', TfidfVectorizer(stop_words='english', max_features=20000)),
    ('clf', LogisticRegression(max_iter=400, class_weight='balanced'))
])

print("Training Fake News model... (this may take a minute)")
pipe.fit(X_train, y_train)

y_pred = pipe.predict(X_test)
print("Classification report:\n", classification_report(y_test, y_pred, target_names=['real','fake']))

joblib.dump(pipe, 'ml_models/fake_news_pipeline.pkl')
print("Saved model to ml_models/fake_news_pipeline.pkl")
