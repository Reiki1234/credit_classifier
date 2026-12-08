import os
import json
import pickle
import mlflow
import mlflow.sklearn

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")
MLFLOW_TRACKING_URI = f"sqlite:///{os.path.join(BASE_DIR, 'mlflow.db')}"

mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
mlflow.set_experiment("credit_classifier")

RUNS = [
    ("eval_results_model.json", "baseline_knn19", "model.pkl", "1.0.0"),
    ("eval_results_model_candidate.json", "candidate_knn1", "model_candidate.pkl", "0.9.0"),
    ("eval_results_model_dummy.json", "dummy_most_frequent", "model_dummy.pkl", "0.1.0"),
]

def main():
    for filename, run_name, model_file, model_version in RUNS:
        results_path = os.path.join(ARTIFACTS_DIR, filename)
        model_path = os.path.join(BASE_DIR, model_file)

        if not os.path.exists(results_path):
            print(f"[mlflow] Пропуск: {results_path} не найден")
            continue
        if not os.path.exists(model_path):
            print(f"[mlflow] Пропуск: {model_path} не найден")
            continue

        with open(results_path, "r", encoding="utf-8") as f:
            results = json.load(f)

        with open(model_path, "rb") as f:
            model = pickle.load(f)

        with mlflow.start_run(run_name=run_name) as run:
            mlflow.log_param("model_file", model_file)
            mlflow.log_param("model_version", model_version)
            mlflow.log_param("n_valid", results.get("n_valid"))
            mlflow.log_param("threshold", 0.70)

            mlflow.log_metric("accuracy", results.get("accuracy", 0.0))
            mlflow.log_metric("precision", results.get("precision", 0.0))
            mlflow.log_metric("recall", results.get("recall", 0.0))
            mlflow.log_metric("f1", results.get("f1", 0.0))

            cm = results.get("confusion_matrix", {})
            mlflow.log_metric("tp", cm.get("tp", 0))
            mlflow.log_metric("tn", cm.get("tn", 0))
            mlflow.log_metric("fp", cm.get("fp", 0))
            mlflow.log_metric("fn", cm.get("fn", 0))

            mlflow.set_tag("model_type", "kNN" if "knn" in run_name else "dummy")
            mlflow.set_tag("eval_set", "eval/eval_set.csv")

            mlflow.log_artifact(results_path)

            mlflow.sklearn.log_model(model, artifact_path="model")

            print(f"[mlflow] Run '{run_name}' записан: run_id={run.info.run_id}, accuracy={results.get('accuracy')}")

    print(f"[mlflow] Готово. Tracking URI: {MLFLOW_TRACKING_URI}")

if __name__ == "__main__":
    main()
