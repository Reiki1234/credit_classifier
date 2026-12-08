import os
import json
import shutil
from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator

BASE_DIR = "/Users/konstantinmerkuskin/Desktop/Питон"
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")
PUBLISHED_DIR = os.path.join(ARTIFACTS_DIR, "published")
MODEL_FILE = "model.pkl"


def prepare(**context):
    required = [
        os.path.join(BASE_DIR, "eval", "eval_set.csv"),
        os.path.join(BASE_DIR, "model.pkl"),
        os.path.join(BASE_DIR, "scaler.pkl"),
    ]
    for path in required:
        if not os.path.exists(path):
            raise FileNotFoundError(f"Не найден обязательный файл: {path}")
    print(f"[prepare] Все файлы на месте: {required}")
    return "prepare_ok"


def evaluate(**context):
    model = context["dag_run"].conf.get("model_file", MODEL_FILE)
    cmd = f"cd {BASE_DIR} && source .venv/bin/activate && python pipeline/evaluate.py {model}"
    os.system(cmd)
    model_name = model.replace(".pkl", "")
    result_path = os.path.join(ARTIFACTS_DIR, f"eval_results_{model_name}.json")
    if not os.path.exists(result_path):
        raise FileNotFoundError(f"Результат eval не найден: {result_path}")
    print(f"[evaluate] Результат: {result_path}")
    return result_path


def validate(**context):
    model = context["dag_run"].conf.get("model_file", MODEL_FILE)
    model_name = model.replace(".pkl", "")
    result_path = os.path.join(ARTIFACTS_DIR, f"eval_results_{model_name}.json")
    cmd = f"cd {BASE_DIR} && source .venv/bin/activate && python pipeline/validate.py {result_path}"
    exit_code = os.system(cmd)
    if exit_code != 0:
        raise ValueError(f"Quality gate не пройден (exit code {exit_code})")
    print(f"[validate] Quality gate пройден")
    return "validate_ok"


def publish(**context):
    model = context["dag_run"].conf.get("model_file", MODEL_FILE)
    model_name = model.replace(".pkl", "")
    os.makedirs(PUBLISHED_DIR, exist_ok=True)
    src = os.path.join(ARTIFACTS_DIR, f"eval_results_{model_name}.json")
    dst = os.path.join(PUBLISHED_DIR, f"published_{model_name}.json")
    shutil.copy(src, dst)
    print(f"[publish] Опубликовано: {dst}")
    return dst


with DAG(
    dag_id="credit_pipeline",
    description="Pipeline: prepare → evaluate → validate → publish",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["credit", "ml"],
    params={
        "model_file": "model.pkl"
    }
) as dag:

    t_prepare = PythonOperator(task_id="prepare", python_callable=prepare)
    t_evaluate = PythonOperator(task_id="evaluate", python_callable=evaluate)
    t_validate = PythonOperator(task_id="validate", python_callable=validate)
    t_publish = PythonOperator(task_id="publish", python_callable=publish)

    t_prepare >> t_evaluate >> t_validate >> t_publish
