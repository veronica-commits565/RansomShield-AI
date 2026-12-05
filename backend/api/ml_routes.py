from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.ml.predict import ThreatPredictor
from backend.monitoring.feature_extractor import FeatureExtractor
from backend.api.monitoring_routes import event_handler

router = APIRouter(prefix="/ml", tags=["Machine Learning"])

class PredictionInput(BaseModel):
    total_events: int = Field(ge=0)
    created: int = Field(ge=0)
    modified: int = Field(ge=0)
    deleted: int = Field(ge=0)
    renamed: int = Field(ge=0)

@router.post("/predict")
def predict_threat(data: PredictionInput):
    try:
        return ThreatPredictor().predict([data.total_events, data.created, data.modified, data.deleted, data.renamed])
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.get("/analyse")
def analyse_current_events():
    events = event_handler.get_events()
    features = FeatureExtractor().extract_features(events)
    result = ThreatPredictor().predict(features["features"])
    return {"features": features, "prediction": result}
