from backend.ml.predict import predict, ThreatPredictor


def test_prediction_legacy_features():
    result = predict({"modified_files_60s": 15, "renamed_files_60s": 8, "suspicious_extension_change": True, "high_cpu": False})
    assert 0 <= result["risk_score"] <= 100


def test_prediction_current_features():
    result = ThreatPredictor().predict([20, 4, 10, 2, 4])
    assert result["prediction"] in {"Normal", "Suspicious"}
    assert 0 <= result["confidence"] <= 100
