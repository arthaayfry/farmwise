import pandas as pd
import pickle
from sklearn.preprocessing import LabelEncoder

# Load training dataset
df = pd.read_csv("crop_train_dataset.csv")

y = df["label"]

# Rebuild encoder
encoder = LabelEncoder()
encoder.fit(y)

# Save new encoder
with open("models/label_encoder.pkl", "wb") as f:
    pickle.dump(encoder, f)

print("✅ Crop label encoder rebuilt successfully")
