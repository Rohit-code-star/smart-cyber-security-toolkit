# ml/check_phishing_csv.py
import pandas as pd
df = pd.read_csv('data/phishing_dataset.csv')
print("Columns:", df.columns.tolist())
print("Shape:", df.shape)
print(df.head(5))
