import pandas as pd
import pickle

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

DATA_PATH = "fertilizer_crop_train.csv"

df = pd.read_csv(DATA_PATH)

crop_encoder = LabelEncoder()
df["crop_enc"] = crop_encoder.fit_transform(df["crop"])

fert_encoder = LabelEncoder()
df["label_enc"] = fert_encoder.fit_transform(df["label"])


FEATURES = [
    "N", "P", "K",
    "temperature", "humidity",
    "ph", "rainfall",
    "crop_enc"
]

X = df[FEATURES]
y = df["label_enc"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

model.fit(X_train, y_train)

preds = model.predict(X_test)

acc = accuracy_score(y_test, preds)

print("Fertilizer Accuracy:", round(acc, 3))

with open("fertilizer_recommender_model.pkl", "wb") as f:
    pickle.dump(model, f)

with open("fertilizer_crop_encoder.pkl", "wb") as f:
    pickle.dump(crop_encoder, f)

with open("fertilizer_label_encoder.pkl", "wb") as f:
    pickle.dump(fert_encoder, f)

