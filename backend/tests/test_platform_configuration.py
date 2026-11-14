from app.checks.mfa_check import MFACheck
from app.checks.legacy_auth_check import LegacyAuthCheck
def test_m365_checks_extract_m365_configuration():
    configuration={
        "m365":{"users":[{"user":"test@example.com","legacy_auth_enabled":False}],"mfa_registration_report":{"available":False,"registrations":[],"reason":"Test limitation"}},
        "azure":{"subscriptions":["azure-test"],"resources":[]}
    }
    mfa_results=MFACheck().execute(configuration)
    legacy_results=LegacyAuthCheck().execute(configuration)
    assert mfa_results[0]["status"]=="NOT_ASSESSED"
    assert legacy_results[0]["status"]=="PASS"
    assert legacy_results[0]["resource"]=="test@example.com"
def test_m365_checks_support_legacy_flat_configuration():
    configuration={"users":[{"user":"test@example.com","legacy_auth_enabled":False}],"mfa_registration_report":{"available":False,"registrations":[],"reason":"Test limitation"}}
    results=LegacyAuthCheck().execute(configuration)

    assert results[0]["status"]=="PASS"
