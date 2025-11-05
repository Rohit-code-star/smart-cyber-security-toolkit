import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
import joblib, os

data_path = "data/fake_profile.csv"
model_dir = "ml_models"
os.makedirs(model_dir, exist_ok=True)

# Load dataset
df = pd.read_csv(data_path)

# Target column is 'class' → rename to label
df.rename(columns={'class': 'label'}, inplace=True)

# Drop missing rows
df = df.dropna()

# Feature columns (use all behavior numeric features)
features = ['pos', 'flw', 'flg', 'bl', 'pic', 'lin', 'cl', 'cz', 'ni', 'erl', 'erc', 
            'lt', 'hc', 'pr', 'fo', 'cs', 'pi']

X = df[features]
y = df['label']  # 0 = real, 1 = fake

# Scale numeric features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train test split
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42, stratify=y
)

# Train model
model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)

# Predictions
pred = model.predict(X_test)
acc = accuracy_score(y_test, pred) * 100

print(f"✅ Fake Profile Model Accuracy: {acc:.2f}%")

# Save model + scaler
joblib.dump(model, f"{model_dir}/fake_profile_model.pkl")
joblib.dump(scaler, f"{model_dir}/fake_profile_scaler.pkl")

print("💾 Model & scaler saved successfully ✅")
