# ml/prepare_fake_news.py
import pandas as pd
# paths (update if names different)
fake = pd.read_csv('data/Fake.csv')
true = pd.read_csv('data/True.csv')

# columns in dataset: Title, Text, Subject, Date (based on screenshot)
# we'll combine Title + Text into a single 'text' column
fake['text'] = fake['title'].fillna('') + '. ' + fake['text'].fillna('')
fake['label'] = 'fake'

true['text'] = true['title'].fillna('') + '. ' + true['text'].fillna('')
true['label'] = 'real'

df = pd.concat([fake[['text','label']], true[['text','label']]], ignore_index=True)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)  # shuffle

df.to_csv('data/fake_news.csv', index=False)
print("Saved combined dataset: data/fake_news.csv  (rows: {})".format(len(df)))
