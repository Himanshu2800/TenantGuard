from app.checks.base import BaseCheck
class SecurityDefaultsCheck(BaseCheck):
    check_id="M365-003"
    name="Security Defaults Check"
    description="Checks whether Microsoft Entra Security Defaults are enabled."
    severity="high"
    platform="m365"

    def execute(self,configuration:dict)->list:
        configuration=self.get_platform_configuration(configuration)
        policy=configuration.get("security_defaults_policy")

        if policy is None or policy.get("available") is False or "isEnabled" not in policy:
            status="NOT_ASSESSED"
            title="Security Defaults status unavailable"
            recommendation="Verify the Microsoft Entra Security Defaults configuration."
        elif policy["isEnabled"] is True:
            status="PASS"
            title="Security Defaults are enabled"
            recommendation="No action required for this control."
        elif policy["isEnabled"] is False:
            status="REVIEW"
            title="Security Defaults are disabled"
            recommendation="Review whether equivalent Conditional Access policies protect the tenant."
        else:
            status="NOT_ASSESSED"
            title="Security Defaults status unavailable"
            recommendation="Verify the Microsoft Entra Security Defaults configuration."
        return [{"check_id":self.check_id,"title":title,"severity":self.severity,"status":status,"resource":"Tenant-wide","evidence":{"is_enabled":policy.get("isEnabled") if policy else None,"reason":policy.get("reason") if policy else None,"data_source":"Microsoft Graph identitySecurityDefaultsEnforcementPolicy"},"recommendation":recommendation}]
