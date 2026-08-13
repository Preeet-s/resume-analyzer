import pandas as pd
import pickle
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split



def clean_text(text):
    text = text.lower()
    
    # remove numbers & special chars
    text = re.sub(r'[^a-zA-Z ]', ' ', text)
    
    # remove extra spaces
    text = re.sub(r'\s+', ' ', text)
    
    # remove very short words (noise)
    text = ' '.join([word for word in text.split() if len(word) > 2])
    
    return text.strip()


# load dataset
df = pd.read_csv("dataset/resume.csv")
df = df.sample(frac=1)

df = df[df["Resume_str"].str.len() > 100]



X = df["Resume_str"].apply(clean_text)
y = df["Category"]


vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=15000,
    ngram_range=(1,3),   
    min_df=2,
    max_df=0.85
)

X_vec = vectorizer.fit_transform(X)

# split data
X_train, X_test, y_train, y_test = train_test_split(
    X_vec, y, test_size=0.2, random_state=42, stratify=y
)

# model = LogisticRegression(max_iter=1000)
model = LogisticRegression(max_iter=2000, class_weight='balanced')
df = df.groupby('Category').filter(lambda x: len(x) >= 50)

# train
model.fit(X_train, y_train)

# accuracy
accuracy = model.score(X_test, y_test)
print("Model Accuracy:", accuracy)

# save model + vectorizer
pickle.dump(model, open("model.pkl", "wb"))
pickle.dump(vectorizer, open("vectorizer.pkl", "wb"))

print(df["Category"].value_counts())
print("Model saved successfully!")