from app.checks.security_defaults_check import SecurityDefaultsCheck
def test_security_defaults_enabled():
    configuration={"m365":{"security_defaults_policy":{"isEnabled":True}}}
    results=SecurityDefaultsCheck().execute(configuration)
    assert results[0]["status"]=="PASS"
def test_security_defaults_disabled():
    configuration={"m365":{"security_defaults_policy":{"isEnabled":False}}}
    results=SecurityDefaultsCheck().execute(configuration)
    assert results[0]["status"]=="REVIEW"
def test_security_defaults_unavailable():
    configuration={"m365":{}}
    results=SecurityDefaultsCheck().execute(configuration)
    assert results[0]["status"]=="NOT_ASSESSED"
