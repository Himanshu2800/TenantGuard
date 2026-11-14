from fastapi import FastAPI
from app.database import engine,Base
from app import models
from app.api.routes.tenants import router as tenant_router
from app.api.routes.assessments import router as assessment_router
from app.api.routes.findings import router as finding_router
from app.api.routes.risk import router as risk_router
from app.api.routes.assessment_results import router as assessment_result_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TenantGuard",
    description="Microsoft 365 and Azure Security Posture Platform",
    version="0.1.0",
)
app.include_router(tenant_router)
app.include_router(assessment_router)
app.include_router(finding_router)
app.include_router(risk_router)
app.include_router(assessment_result_router)

@app.get("/health")
def health():
    return{
        "status": "healthy",
        "product":"TenantGuard"
    }