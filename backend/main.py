
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.monitoring_routes import router as monitoring_router
from backend.api.ml_routes import router as ml_router
from backend.api.ai_routes import router as ai_router
from backend.api.report_routes import router as report_router
from backend.api.agent_routes import router as agent_router


app = FastAPI(
    title="RansomShield AI",
    description="Student mini-project for ransomware behaviour monitoring and analysis",
    version="2.0.0"
)


# Allow local development and deployed GitHub Pages frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://jayaprakash0000.github.io"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Register API routers
app.include_router(monitoring_router)
app.include_router(ml_router)
app.include_router(ai_router)
app.include_router(report_router)
app.include_router(agent_router)


@app.get("/")
def home():
    return {
        "message": "RansomShield AI API is running",
        "status": "running",
        "version": app.version
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "RansomShield AI"
    }
