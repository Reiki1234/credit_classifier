Паспорт проекта: Кредитный классификатор

1. Задача и пользователь
- Задача: бинарная классификация - одобрить кредит (1) или отказать (0)
- Пользователь: кредитный аналитик / сотрудник банка
- Вариант: В (небольшая ML-модель, kNN на scikit-learn)
- Версия проекта: 1.0.0

2. Репозиторий и версии
- Репозиторий: https://github.com/Reiki1234/credit_classifier
- Commit / tag: `e304556` (main)
- Python: 3.11
- Основные библиотеки: scikit-learn 1.9.0, fastapi 0.115.0, uvicorn 0.32.0, pandas 2.2.3, numpy 2.1.3, streamlit 1.40.0, mlflow 2.17.2, apache-airflow 2.10.3
- Данные: `loan_risk_prediction_dataset.csv` (Kaggle), 8 признаков после удаления `City` и `dropna`
- Eval-набор: `eval/eval_set.csv`, 22 случая (normal, boundary, hard, invalid)
- Модель: `model.pkl` - KNeighborsClassifier(n_neighbors=19, metric='manhattan', weights='distance')
- Scaler: `scaler.pkl` - StandardScaler
- Признаки: Age, Income, LoanAmount, CreditScore, YearsExperience, Gender, Education, EmploymentType

3. Метрики и качество
- Главная метрика: accuracy
- Порог: 0.70 (обоснован в `eval/rubric.md`)
- Baseline (`model.pkl`): accuracy = 1.00, F1 = 1.00
- Кандидат (`model_candidate.pkl`, kNN с 1 соседом): accuracy = 0.90, F1 = 0.875
- Dummy (`model_dummy.pkl`, most_frequent): accuracy = 0.60, F1 = 0.00 → **заблокирован gate**

Ошибочные случаи кандидата
1. id = 9: ожидалось 1 (одобрен), предсказано 0. Причина: 1 сосед слишком чувствителен к выбросам
2. id = 20: ожидалось 0 (отказано), предсказано 1. Причина: ложноположительное срабатывание — опасная ошибка в кредитном скоринге

4. MLflow
- Experiment: `credit_classifier`
- Run ID (baseline): `85f97886414d41ed8252ecf235fec966`, accuracy 1.0
- Run ID (candidate): `4f1daab048cf4fbca63345ba58de451a`, accuracy 0.9
- Run ID (dummy): `05eaef28191f4770b80d42a0049b9215`, accuracy 0.6
- Registry: `credit_classifier` v1 (baseline), v2 (candidate)
- Tracking URI: `sqlite:///mlflow.db`

5. Pipeline и Airflow
- Шаги: prepare → evaluate → validate → publish
- DAG: `credit_pipeline` (`dags/credit_pipeline.py`)
- Успешный запуск: baseline, все шаги success
- Заблокированный запуск: `model_dummy.pkl`, validate failed, publish не запустился
- Повторный запуск: Clear на DAG, артефакты не ломаются

6. Сервис и Docker
- API: FastAPI, маршруты `GET /`, `GET /health`, `GET /version`, `POST /predict`
- Docker-образ: `credit-classifier:1.0.0`
- Smoke-test: `/health` → 200, `/predict` → 200 с `request_id`, `probability`, `model_version`
- Тесты: `tests/test_api.py`, 5 тестов, все PASSED
- CI: `.github/workflows/ci.yml` - pytest + quality gate

7. Мониторинг и безопасность
- Логи: `request_id`, `prediction`, `probability`, `model_version`, `timestamp`
- Сигнал качества: если accuracy на живых данных < 0.70 - разбираемся / откатываем
- Rollback: переключить Docker-тег на предыдущую версию (например, `credit-classifier:0.9.0`) и повторить smoke-test
- Безопасность: валидация входа (диапазоны), лимиты полей, нет настоящих ключей в репозитории
