from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

BASE = Path(__file__).resolve().parent
DATASET_PATH = BASE / "dataset.csv"
MODEL_PATH = BASE / "model.pkl"


def train_model():
    data = pd.read_csv(DATASET_PATH)
    columns = ["total_events", "created", "modified", "deleted", "renamed"]
    X, y = data[columns], data["label"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.25, random_state=42, stratify=y)
    model = RandomForestClassifier(n_estimators=120, random_state=42, class_weight="balanced")
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    print(f"Validation accuracy: {accuracy_score(y_test, predictions):.2%}")
    print(classification_report(y_test, predictions, zero_division=0))
    joblib.dump(model, MODEL_PATH)
    return model

if __name__ == "__main__":
    train_model()
