import msal
from app.core.config import settings
class GraphAuthenticator:
    def __init__(self):
        self.client = msal.ConfidentialClientApplication(
            client_id = settings.client_id,
            client_credential=settings.client_secret.get_secret_value(),
            authority=f"https://login.microsoftonline.com/{settings.tenant_id}"
        )
    def get_access_token(self) -> str:
        result = self.client.acquire_token_for_client(
            scopes=["https://graph.microsoft.com/.default"]
        )
        if "access_token" in result:
            return result ["access_token"]
        error=result.get("error","unknown_error")
        description=result.get("error_description","No details provided")

        raise RuntimeError(
            f"Microsoft authentication failed:{error} - {description}"
        )
