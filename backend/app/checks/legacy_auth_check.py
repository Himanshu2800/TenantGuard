from app.checks.base import BaseCheck
class LegacyAuthCheck(BaseCheck):
    check_id = "M365-002"
    name = "Legacy Authentication Check"
    description = "Checks whether legacy authentication is enabled."
    severity = "critical"
    platform="m365"

    def execute(self,configuration:dict)->list:
        configuration=self.get_platform_configuration(configuration)
        results=[]
        users=configuration.get("users")

        if users is None:
            return [{
                "check_id": self.check_id,
                "title": "Legacy authentication status could not be determined",
                "severity": self.severity,
                "status": "NOT_ASSESSED",
                "resource": "Tenant-wide",
                "evidence": configuration,
                "recommendation": "Verify legacy authentication configuration and data availability."
            }]

        for user in users:
            legacy_auth_enabled = user.get("legacy_auth_enabled")

            if legacy_auth_enabled is True:
                status = "FAIL"
                title = "Legacy authentication is enabled"
                recommendation = "Disable legacy authentication and enforce modern authentication."

            elif legacy_auth_enabled is False:
                status = "PASS"
                title = "Legacy authentication is disabled"
                recommendation = "No action required."

            else:
                status = "NOT_ASSESSED"
                title = "Legacy authentication status could not be determined"
                recommendation = "Verify legacy authentication configuration and data availability."

            results.append({
                "check_id": self.check_id,
                "title": title,
                "severity": self.severity,
                "status": status,
                "resource": user["user"],
                "evidence": {
                    "user": user["user"],
                    "legacy_auth_enabled": legacy_auth_enabled
                },
                "recommendation": recommendation
            })

        return results