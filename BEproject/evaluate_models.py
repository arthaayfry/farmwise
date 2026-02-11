import pandas as pd
import numpy as np
import pickle
import xgboost as xgb

from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    f1_score,
    accuracy_score
)


# ============================
# PATHS
# ============================

CROP_TEST_PATH = "crop_test_dataset.csv"
FERT_DATA_PATH = "fertilizer_crop_train.csv"


# ============================
# LOAD MODELS & ENCODERS
# ============================

def load_models():

    # Crop Model
    crop_model = xgb.XGBClassifier()
    crop_model.load_model("models/xgboost_model.json")

    with open("models/label_encoder.pkl", "rb") as f:
        crop_encoder = pickle.load(f)

    # Fertilizer Model
    with open("fertilizer_recommender_model.pkl", "rb") as f:
        fert_model = pickle.load(f)

    with open("fertilizer_crop_encoder.pkl", "rb") as f:
        fert_crop_enc = pickle.load(f)

    with open("fertilizer_label_encoder.pkl", "rb") as f:
        fert_label_enc = pickle.load(f)


    return crop_model, crop_encoder, fert_model, fert_crop_enc, fert_label_enc


# ============================
# CROP MODEL EVALUATION
# ============================

def evaluate_crop_model(model, encoder):

    FEATURES = ["N","P","K","temperature","humidity","ph","rainfall"]

    df = pd.read_csv(CROP_TEST_PATH)

    X = df[FEATURES]
    y_true = encoder.transform(df["label"])

    y_pred = model.predict(X, validate_features=False)


    print("\n==============================")
    print("🌾 CROP MODEL EVALUATION")
    print("==============================")

    print("Accuracy:", round(accuracy_score(y_true, y_pred), 4))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_true, y_pred))


    print("\nClassification Report:")
    print(classification_report(
        y_true,
        y_pred,
        target_names=encoder.classes_,
        zero_division=0
    ))


    print("Macro F1:", round(f1_score(y_true, y_pred, average="macro"), 4))
    print("Micro F1:", round(f1_score(y_true, y_pred, average="micro"), 4))
    print("Weighted F1:", round(f1_score(y_true, y_pred, average="weighted"), 4))



# ============================
# FERTILIZER MODEL EVALUATION
# ============================

def evaluate_fertilizer_model(model, crop_enc, label_enc):

    FEATURES = [
        "N","P","K",
        "temperature","humidity",
        "ph","rainfall",
        "crop_enc"
    ]


    df = pd.read_csv(FERT_DATA_PATH)

    # Encode crop and label
    df["crop_enc"] = crop_enc.transform(df["crop"])
    y_true = label_enc.transform(df["label"])

    X = df[FEATURES]


    y_pred = model.predict(X)


    print("\n==============================")
    print("🌱 FERTILIZER MODEL EVALUATION")
    print("==============================")

    print("Accuracy:", round(accuracy_score(y_true, y_pred), 4))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_true, y_pred))


    print("\nClassification Report:")
    print(classification_report(
        y_true,
        y_pred,
        target_names=label_enc.classes_,
        zero_division=0
    ))


    print("Macro F1:", round(f1_score(y_true, y_pred, average="macro"), 4))
    print("Micro F1:", round(f1_score(y_true, y_pred, average="micro"), 4))
    print("Weighted F1:", round(f1_score(y_true, y_pred, average="weighted"), 4))



# ============================
# MAIN
# ============================

def main():

    crop_model, crop_enc, fert_model, fert_crop_enc, fert_label_enc = load_models()

    evaluate_crop_model(crop_model, crop_enc)

    evaluate_fertilizer_model(
        fert_model,
        fert_crop_enc,
        fert_label_enc
    )


if __name__ == "__main__":
    main()
