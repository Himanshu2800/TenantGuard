from types import SimpleNamespace
from app.services.risk_engine import calculate_total_risk


# Create sample findings without using the database
findings = [
    SimpleNamespace(severity="high", status="open"),
    SimpleNamespace(severity="critical", status="open"),
    SimpleNamespace(severity="medium", status="resolved"),
    SimpleNamespace(severity="low", status="ignored"),
]

score = calculate_total_risk(findings)

print("Risk Score:", score)

assert score == 40

print("Resolved and ignored findings test passed!")