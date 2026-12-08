import os
import sys
import json
import pickle
import pandas as pd
import numpy as np
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, os.getenv("MODEL_PATH", "model.pkl"))
if len(sys.argv) > 1:
    MODEL_PATH = os.path.join(BASE_DIR, sys.argv[1])
SCALER_PATH = os.path.join(BASE_DIR, os.getenv("SCALER_PATH", "scaler.pkl"))
EVAL_PATH = os.path.join(BASE_DIR, "eval", "eval_set.csv")
MODEL_NAME = os.path.basename(MODEL_PATH).replace(".pkl", "")
OUTPUT_PATH = os.path.join(BASE_DIR, "artifacts", f"eval_results_{MODEL_NAME}.json")

FEATURES = ["Age", "Income", "LoanAmount", "CreditScore", "YearsExperience", "Gender", "Education", "EmploymentType"]

def load_artifacts():
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    with open(SCALER_PATH, "rb") as f:
        scaler = pickle.load(f)
    return model, scaler

def main():
    print(f"[evaluate] Загрузка модели: {MODEL_PATH}")
    model, scaler = load_artifacts()

    print(f"[evaluate] Загрузка eval-набора: {EVAL_PATH}")
    df = pd.read_csv(EVAL_PATH)

    valid_df = df[df["category"].isin(["normal", "boundary", "hard"])].copy()
    print(f"[evaluate] Валидных случаев: {len(valid_df)}")

    X = valid_df[FEATURES]
    y_true = valid_df["expected"].values

    X_scaled = scaler.transform(X)
    y_pred = model.predict(X_scaled)

    accuracy = float((y_pred == y_true).mean())

    tp = int(((y_pred == 1) & (y_true == 1)).sum())
    tn = int(((y_pred == 0) & (y_true == 0)).sum())
    fp = int(((y_pred == 1) & (y_true == 0)).sum())
    fn = int(((y_pred == 0) & (y_true == 1)).sum())

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0

    errors = []
    for i, (idx, row) in enumerate(valid_df.iterrows()):
        if y_pred[i] != y_true[i]:
            errors.append({
                "id": int(row["id"]),
                "expected": int(y_true[i]),
                "predicted": int(y_pred[i]),
                "comment": row["comment"]
            })

    results = {
        "timestamp": datetime.utcnow().isoformat(),
        "model_path": MODEL_PATH,
        "scaler_path": SCALER_PATH,
        "eval_path": EVAL_PATH,
        "n_valid": len(valid_df),
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "confusion_matrix": {"tp": tp, "tn": tn, "fp": fp, "fn": fn},
        "errors": errors
    }

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"[evaluate] Результаты сохранены: {OUTPUT_PATH}")
    print(f"[evaluate] Accuracy: {accuracy:.4f}")
    print(f"[evaluate] F1: {f1:.4f}")
    print(f"[evaluate] Матрица ошибок: TP={tp}, TN={tn}, FP={fp}, FN={fn}")
    if errors:
        print(f"[evaluate] Ошибочных случаев: {len(errors)}")
        for e in errors:
            print(f"  - id={e['id']}: expected={e['expected']}, predicted={e['predicted']} ({e['comment']})")
    else:
        print("[evaluate] Ошибочных случаев нет")

if __name__ == "__main__":
    main()
