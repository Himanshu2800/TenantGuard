
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models import Tenant, Assessment, AssessmentResult
@pytest.fixture
def test_client():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    TestingSessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
    Base.metadata.create_all(bind=engine)

    db=TestingSessionLocal()
    tenant_a=Tenant(id="tenant-a",name="Tenant A")
    tenant_b=Tenant(id="tenant-b",name="Tenant B")
    assessment=Assessment(id="assessment-a",tenant_id="tenant-a",status="completed")
    result=AssessmentResult(id="result-a",tenant_id="tenant-a",assessment_id="assessment-a",check_id="M365-001",title="MFA registration check",severity="high",status="NOT_ASSESSED",resource="Tenant-wide",evidence={"reason":"Test evidence"},recommendation="Verify MFA registration.")
    db.add_all([tenant_a,tenant_b,assessment,result])
    db.commit()
    db.close()
    def override_get_db():
        session=TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()
    app.dependency_overrides[get_db]=override_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
def test_tenant_can_access_own_results(test_client):
    response=test_client.get("/tenants/tenant-a/assessments/assessment-a/results")
    assert response.status_code==200
    assert len(response.json())==1
    assert response.json()[0]["check_id"]=="M365-001"
def test_unknown_tenant_is_rejected(test_client):
    response=test_client.get("/tenants/unknown-tenant/assessments/assessment-a/results")
    assert response.status_code==404
    assert response.json()["detail"]=="Tenant not found"
def test_cross_tenant_access_is_rejected(test_client):
    response=test_client.get("/tenants/tenant-b/assessments/assessment-a/results")
    assert response.status_code==404
    assert response.json()["detail"]=="Assessment not found"
