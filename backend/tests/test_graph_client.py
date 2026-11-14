import pytest
import httpx
import app.services.graph_client as graph_module
from app.services.graph_client import GraphClient
from app.services.graph_auth import GraphAuthenticator
class FakeResponse:
    def __init__(self,status_code=200,data=None,json_error=None):
        self.status_code=status_code
        self.data=data
        self.json_error=json_error
        self.is_success=200<=status_code<300
    def json(self):
        if self.json_error:
            raise ValueError("Invalid JSON")
        return self.data
class FakeClient:
    def __init__(self,response):
        self.response=response
    def __enter__(self):
        return self
    def __exit__(self,*args):
        pass
    def get(self,*args,**kwargs):
        if isinstance(self.response,Exception):
            raise self.response
        return self.response
def setup_client(monkeypatch,response):
    monkeypatch.setattr(GraphAuthenticator,"get_access_token",lambda self:"test-token")
    monkeypatch.setattr(graph_module.httpx,"Client",lambda **kwargs:FakeClient(response))
    return GraphClient()
def test_security_defaults_success(monkeypatch):
    client=setup_client(monkeypatch,FakeResponse(data={"isEnabled":True}))
    result=client.get_security_defaults_policy()
    assert result["available"] is True
    assert result["isEnabled"] is True
def test_guest_invitation_success(monkeypatch):
    client=setup_client(monkeypatch,FakeResponse(data={"allowInvitesFrom":"everyone"}))
    result=client.get_authorization_policy()
    assert result["available"] is True
    assert result["allowInvitesFrom"]=="everyone"
def test_policy_permission_error(monkeypatch):
    response=FakeResponse(403,{"error":{"code":"Authorization_RequestDenied","message":"Insufficient privileges"}})
    client=setup_client(monkeypatch,response)
    result=client.get_security_defaults_policy()
    assert result["available"] is False
    assert "Authorization_RequestDenied" in result["reason"]
def test_policy_licensing_error(monkeypatch):
    response=FakeResponse(403,{"error":{"code":"Authentication_RequestFromNonPremiumTenantOrB2CTenant","message":"License required"}})
    client=setup_client(monkeypatch,response)
    result=client.get_security_defaults_policy()
    assert result["available"] is False
    assert "licensing" in result["reason"]
def test_policy_timeout(monkeypatch):
    client=setup_client(monkeypatch,httpx.TimeoutException("Request timed out"))
    result=client.get_authorization_policy()
    assert result["available"] is False
    assert "timed out" in result["reason"].lower()
def test_policy_malformed_json(monkeypatch):
    client=setup_client(monkeypatch,FakeResponse(json_error=True))
    result=client.get_security_defaults_policy()
    assert result["available"] is False
def test_policy_unexpected_json_structure(monkeypatch):
    client=setup_client(monkeypatch,FakeResponse(data=["unexpected","response"]))
    result=client.get_security_defaults_policy()
    assert result["available"] is False
