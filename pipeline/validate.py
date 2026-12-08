"""
Quality gate: проверяет, что accuracy >= порога.
Запуск: python pipeline/validate.py artifacts/eval_results_model.json
"""
import os
import sys
import json

THRESHOLD = 0.70

def main():
    if len(sys.argv) < 2:
        print("Использование: python pipeline/validate.py <путь_к_eval_results.json>")
        sys.exit(1)

    results_path = sys.argv[1]

    if not os.path.exists(results_path):
        print(f"[validate] FAIL: файл не найден: {results_path}")
        sys.exit(1)

    with open(results_path, "r", encoding="utf-8") as f:
        results = json.load(f)

    accuracy = results.get("accuracy", 0.0)
    model_path = results.get("model_path", "unknown")

    print(f"[validate] Модель: {model_path}")
    print(f"[validate] Accuracy: {accuracy:.4f}")
    print(f"[validate] Порог: {THRESHOLD:.2f}")

    if accuracy >= THRESHOLD:
        print(f"[validate] PASS: accuracy {accuracy:.4f} >= {THRESHOLD:.2f}")
        sys.exit(0)
    else:
        print(f"[validate] FAIL: accuracy {accuracy:.4f} < {THRESHOLD:.2f}")
        sys.exit(1)

if __name__ == "__main__":
    main()
PYEOf
cat > pipeline/validate.py << 'PYEOF'
"""
Quality gate: проверяет, что accuracy >= порога.
Запуск: python pipeline/validate.py artifacts/eval_results_model.json
"""
import os
import sys
import json

THRESHOLD = 0.70

def main():
    if len(sys.argv) < 2:
        print("Использование: python pipeline/validate.py <путь_к_eval_results.json>")
        sys.exit(1)

    results_path = sys.argv[1]

    if not os.path.exists(results_path):
        print(f"[validate] FAIL: файл не найден: {results_path}")
        sys.exit(1)

    with open(results_path, "r", encoding="utf-8") as f:
        results = json.load(f)

    accuracy = results.get("accuracy", 0.0)
    model_path = results.get("model_path", "unknown")

    print(f"[validate] Модель: {model_path}")
    print(f"[validate] Accuracy: {accuracy:.4f}")
    print(f"[validate] Порог: {THRESHOLD:.2f}")

    if accuracy >= THRESHOLD:
        print(f"[validate] PASS: accuracy {accuracy:.4f} >= {THRESHOLD:.2f}")
        sys.exit(0)
    else:
        print(f"[validate] FAIL: accuracy {accuracy:.4f} < {THRESHOLD:.2f}")
        sys.exit(1)

if __name__ == "__main__":
    main()
