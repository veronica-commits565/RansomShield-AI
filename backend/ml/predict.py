from pathlib import Path
import joblib
import pandas as pd

MODEL_PATH = Path(__file__).with_name("model.pkl")


class ThreatPredictor:
    def __init__(self):
        try:
            self.model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
        except Exception:
            # If the local sklearn version differs, use the built-in scoring fallback.
            self.model = None

    def predict(self, features):
        if isinstance(features, dict):
            values = [features.get(k, 0) for k in ("total_events", "created", "modified", "deleted", "renamed")]
        else:
            values = list(features)
        if len(values) != 5:
            raise ValueError("Expected five features: total, created, modified, deleted, renamed")
        if self.model is not None:
            sample = pd.DataFrame([values], columns=["total_events", "created", "modified", "deleted", "renamed"]) if hasattr(self.model, "feature_names_in_") else [values]
            prediction = int(self.model.predict(sample)[0])
            confidence = float(max(self.model.predict_proba(sample)[0])) * 100
        else:
            total, created, modified, deleted, renamed = values
            score = min(100, renamed * 9 + max(0, modified - 12) * 1.5 + max(0, total - 25) * .35 + deleted * .4)
            prediction, confidence = int(score >= 45), min(99.0, 55 + score * .4)
        return {"prediction": "Suspicious" if prediction else "Normal",
                "risk": "High" if prediction else "Low", "confidence": round(confidence, 2)}


def predict(features):
    # Backwards-compatible helper used by the original mini-project tests.
    if isinstance(features, dict) and "modified_files_60s" in features:
        modified = int(features.get("modified_files_60s", 0))
        renamed = int(features.get("renamed_files_60s", 0))
        score = min(100, modified * 2 + renamed * 7 + (20 if features.get("suspicious_extension_change") else 0) + (10 if features.get("high_cpu") else 0))
        return {"risk_score": score, "risk_level": "HIGH" if score >= 60 else "MEDIUM" if score >= 30 else "LOW"}
    return ThreatPredictor().predict(features)
