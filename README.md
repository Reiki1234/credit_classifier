Бинарная классификация: одобрить кредит (1) или отказать (0). Модель - kNN (scikit-learn)

- `app/main.py` - FastAPI-сервис
- `app/streamlit_app.py` - Streamlit-интерфейс
- `src/train.py` - обучение модели
- `pipeline/evaluate.py` - оценка на eval-наборе
- `pipeline/validate.py` - quality gate
- `pipeline/log_to_mlflow.py` - запись в MLflow
- `dags/credit_pipeline.py` - Airflow DAG