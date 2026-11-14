import pytest
from app.checks.registry import CheckRegistry,registry
from app.checks.mfa_check import MFACheck
from app.checks.legacy_auth_check import LegacyAuthCheck
def test_registry_returns_all_checks():
    checks=registry.get_checks()
    assert len(checks)==4
    assert {check.check_id for check in checks}=={"M365-001","M365-002","M365-003","M365-004"}
def test_registry_filters_by_platform():
    checks=registry.get_checks("m365")
    assert len(checks)==4
    assert all(check.platform=="m365" for check in checks)
def test_registry_rejects_duplicate_check_ids():
    test_registry=CheckRegistry()
    test_registry.register(MFACheck)
    with pytest.raises(ValueError,match="Check already registered"):
        test_registry.register(MFACheck)
def test_registry_returns_fresh_instances():
    first=registry.get_checks()
    second=registry.get_checks()
    assert first[0] is not second[0]
