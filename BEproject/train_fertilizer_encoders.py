import pandas as pd
import pickle
from sklearn.preprocessing import LabelEncoder

DATA_PATH = "fertilizer_crop_train.csv"

df = pd.read_csv(DATA_PATH)

crop_encoder = LabelEncoder()
df["crop_enc"] = crop_encoder.fit_transform(df["crop"])

fertilizer_encoder = LabelEncoder()
df["label_enc"] = fertilizer_encoder.fit_transform(df["label"])

with open("fertilizer_crop_encoder.pkl", "wb") as f:
    pickle.dump(crop_encoder, f)

with open("fertilizer_label_encoder.pkl", "wb") as f:
    pickle.dump(fertilizer_encoder, f)

print("✅ Fertilizer encoders created successfully")
