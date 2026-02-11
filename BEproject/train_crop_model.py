import pandas as pd
import numpy as np
import pickle
import os

from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, f1_score

import lightgbm as lgb
import xgboost as xgb

TRAIN_DATA_PATH = "crop_train_dataset.csv"
TEST_DATA_PATH = "crop_test_dataset.csv"
MODEL_DIR = "models"

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

os.makedirs(MODEL_DIR, exist_ok=True)

train_df = pd.read_csv(TRAIN_DATA_PATH)

X_train = train_df[FEATURES]
y_train = train_df["label"]

le = LabelEncoder()
y_train_enc = le.fit_transform(y_train)
num_classes = len(le.classes_)

# Save label encoder
with open(f"{MODEL_DIR}/label_encoder.pkl", "wb") as f:
    pickle.dump(le, f)

test_df = pd.read_csv(TEST_DATA_PATH)

X_test = test_df[FEATURES]
y_test = le.transform(test_df["label"])  # transform, not fit

lgb_model = lgb.LGBMClassifier(
    objective="multiclass",
    num_class=num_classes,
    n_estimators=200,
    learning_rate=0.05,
    num_leaves=31,
    max_depth=7,
    min_child_samples=20,
    subsample=0.85,
    colsample_bytree=0.85,
    reg_alpha=0.3,
    reg_lambda=0.8,
    random_state=42,
    verbosity=-1
)

lgb_model.fit(X_train, y_train_enc)

lgb_train_preds = lgb_model.predict(X_train)
lgb_test_preds = lgb_model.predict(X_test)

lgb_train_acc = accuracy_score(y_train_enc, lgb_train_preds)
lgb_test_acc = accuracy_score(y_test, lgb_test_preds)
lgb_macro_f1 = f1_score(y_test, lgb_test_preds, average="macro")

print("\nLightGBM (Baseline) Performance")
print("Training Accuracy :", round(lgb_train_acc, 3))
print("Testing Accuracy  :", round(lgb_test_acc, 3))
print("Macro F1-score    :", round(lgb_macro_f1, 3))
print(
    classification_report(
        y_test,
        lgb_test_preds,
        zero_division=0
    )
)

lgb_model.booster_.save_model(f"{MODEL_DIR}/lightgbm_model.txt")

xgb_model = xgb.XGBClassifier(
    objective="multi:softprob",
    num_class=num_classes,
    n_estimators=150,
    learning_rate=0.05,
    max_depth=4,
    subsample=0.7,
    colsample_bytree=0.7,
    reg_alpha=1.0,
    reg_lambda=2.0,
    eval_metric="mlogloss",
    random_state=42
)

xgb_model.fit(X_train, y_train_enc)

xgb_train_preds = xgb_model.predict(X_train)
xgb_test_preds = xgb_model.predict(X_test)

xgb_train_acc = accuracy_score(y_train_enc, xgb_train_preds)
xgb_test_acc = accuracy_score(y_test, xgb_test_preds)
xgb_macro_f1 = f1_score(y_test, xgb_test_preds, average="macro")

print("\nXGBoost (FINAL MODEL) Performance")
print("Training Accuracy :", round(xgb_train_acc, 3))
print("Testing Accuracy  :", round(xgb_test_acc, 3))
print("Macro F1-score    :", round(xgb_macro_f1, 3))

xgb_model.save_model(f"{MODEL_DIR}/xgboost_model.json")

results = {
    "LightGBM_baseline": {
        "train_accuracy": float(lgb_train_acc),
        "test_accuracy": float(lgb_test_acc),
        "macro_f1": float(lgb_macro_f1)
    },
    "XGBoost_final": {
        "train_accuracy": float(xgb_train_acc),
        "test_accuracy": float(xgb_test_acc),
        "macro_f1": float(xgb_macro_f1)
    }
}

with open(f"{MODEL_DIR}/cropmodel_results.pkl", "wb") as f:
    pickle.dump(results, f)

print("\nModels and evaluation results saved successfully.")
