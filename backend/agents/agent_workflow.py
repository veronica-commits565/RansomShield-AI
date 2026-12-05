from backend.agents.monitoring_agent import monitoring_agent
from backend.agents.behaviour_agent import behaviour_agent
from backend.agents.investigation_agent import investigation_agent
from backend.agents.risk_agent import risk_agent
from backend.agents.response_agent import response_agent
from backend.monitoring.feature_extractor import FeatureExtractor
from backend.ml.predict import ThreatPredictor


def run_agent_workflow(events):
    monitored = monitoring_agent(events)
    behaviour = behaviour_agent(monitored)
    features = FeatureExtractor().extract_features(monitored)
    ml_prediction = ThreatPredictor().predict(features["features"])
    investigation = investigation_agent("Investigate this file activity pattern: " + str(behaviour))
    risk = risk_agent(behaviour)
    response = response_agent(risk)
    return {"monitoring": monitored, "behaviour": behaviour, "features": features,
            "ml_prediction": ml_prediction, "investigation": investigation,
            "risk": risk, "response": response}
