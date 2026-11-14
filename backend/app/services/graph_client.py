import httpx
from app.services.graph_auth import GraphAuthenticator
class GraphClient:
    BASE_URL = "https://graph.microsoft.com/v1.0"
    def __init__(self):
        self.authenticator = GraphAuthenticator()
    def _get_error_reason(self,response):
        try:
            error=response.json().get("error",{})
            code=error.get("code","Unknown")
            message=error.get("message","No error message provided")
            if code=="Authentication_RequestFromNonPremiumTenantOrB2CTenant":
                return "Required Microsoft Entra premium licensing is unavailable."
            return f"Graph API error {response.status_code}: {code} - {message}"
        except ValueError:
            return f"Graph API returned HTTP {response.status_code}."
    def get_users(self) -> list:
        access_token=self.authenticator.get_access_token()
        headers={"Authorization":f"Bearer {access_token}","Accept":"application/json"}
        url=f"{self.BASE_URL}/users"
        params={"$select":"id,displayName,userPrincipalName,accountEnabled","$top":100}
        users=[]
        with httpx.Client(timeout=30.0) as client:
            while url:
                response=client.get(url,headers=headers,params=params)
                response.raise_for_status()
                data=response.json()
                users.extend(data.get("value",[]))
                url=data.get("@odata.nextLink")
                params=None
        return users
    def get_mfa_registration_details(self) -> dict:
        registrations=[]
        try:
            access_token=self.authenticator.get_access_token()
            headers={"Authorization":f"Bearer {access_token}","Accept":"application/json"}
            url=f"{self.BASE_URL}/reports/authenticationMethods/userRegistrationDetails"

            with httpx.Client(timeout=30.0) as client:
                while url:
                    response=client.get(url,headers=headers)
                    if not response.is_success:
                        return {"available":False,"data":None,"registrations":[],"reason":self._get_error_reason(response)}
                    data=response.json()
                    registrations.extend(data.get("value",[]))
                    url=data.get("@odata.nextLink")

            return {"available":True,"data":None,"registrations":registrations,"reason":None}
        except (httpx.RequestError,ValueError) as error:
            return {"available":False,"data":None,"registrations":[],"reason":str(error)}
    
    def _get_policy(self,endpoint,field):
        try:
            access_token=self.authenticator.get_access_token()
            headers={"Authorization":f"Bearer {access_token}","Accept":"application/json"}
            url=f"{self.BASE_URL}/policies/{endpoint}"

            with httpx.Client(timeout=30.0) as client:
                response=client.get(url,headers=headers,params={"$select":field})
                if not response.is_success:
                    return {"available":False,field:None,"reason":self._get_error_reason(response)}
                data=response.json()

            if not isinstance(data,dict) or field not in data:
                return {"available":False,field:None,"reason":"Microsoft Graph returned an unexpected policy response."}

            return {"available":True,field:data[field],"reason":None}

        except (httpx.RequestError,ValueError) as error:
            return {"available":False,field:None,"reason":str(error)}

    def get_security_defaults_policy(self) -> dict:
        return self._get_policy("identitySecurityDefaultsEnforcementPolicy","isEnabled")
    def get_authorization_policy(self) -> dict:
        return self._get_policy("authorizationPolicy","allowInvitesFrom")
