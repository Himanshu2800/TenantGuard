from app.checks.base import BaseCheck
class MFACheck(BaseCheck):
    check_id="M365-001"
    name="MFA Registration Check"
    description="Checks whether users have registered for MFA."
    severity="high"
    platform="m365"
    def execute(self,configuration:dict)->list:
        results=[]
        configuration=self.get_platform_configuration(configuration)
        users=configuration.get("users",[])
        report=configuration.get("mfa_registration_report")
        if report is None or not report.get("available"):
            reason=report.get("reason") if report else "MFA registration report was not provided."
            return [{"check_id":self.check_id,"title":"MFA registration could not be assessed","severity":self.severity,"status":"NOT_ASSESSED","resource":"Tenant-wide","evidence":{"reason":reason,"data_source":"Microsoft Graph MFA registration report"},"recommendation":"Verify MFA registration using an appropriately licensed Microsoft Entra environment."}]
        registrations=report.get("registrations",[])
        registration_map={record.get("userPrincipalName"):record for record in registrations if record.get("userPrincipalName")}
        for user in users:
            username=user.get("user")
            registration=registration_map.get(username)
            if registration is None:
                status="NOT_ASSESSED"
                title="MFA registration data unavailable"
                recommendation="Verify whether registration data is available for this user."
                is_registered=None
            else:
                is_registered=registration.get("isMfaRegistered")
                if is_registered is True:
                    status="PASS"
                    title="MFA registration completed"
                    recommendation="No registration action required."
                elif is_registered is False:
                    status="FAIL"
                    title="MFA registration incomplete"
                    recommendation="Ask the user to register an appropriate multifactor authentication method."
                else:
                    status="NOT_ASSESSED"
                    title="MFA registration status unknown"
                    recommendation="Verify MFA registration data for this user."
            results.append({"check_id":self.check_id,"title":title,"severity":self.severity,"status":status,"resource":username or "Unknown user","evidence":{"user":username,"is_mfa_registered":is_registered,"data_source":"Microsoft Graph MFA registration report"},"recommendation":recommendation})
        return results
