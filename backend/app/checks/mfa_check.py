from app.checks.base import BaseCheck


class MFACheck(BaseCheck):
    check_id = "M365-001"
    name = "MFA Configuration Check"
    description = "Checks whether MFA is enabled for users."
    severity = "high"

    def execute(self, configuration: dict) -> list:
        results = []

        users = configuration.get("users")

        if users is None:
            return [{
                "check_id": self.check_id,
                "title": "MFA status could not be determined",
                "severity": self.severity,
                "status": "NOT_ASSESSED",
                "resource": "Tenant-wide",
                "evidence": configuration,
                "recommendation": "Verify MFA configuration and data availability."
            }]

        for user in users:
            mfa_enabled = user.get("mfa_enabled")

            if mfa_enabled is False:
                status = "FAIL"
                title = "MFA is not enabled"
                recommendation = "Enable MFA for the user."

            elif mfa_enabled is True:
                status = "PASS"
                title = "MFA is enabled"
                recommendation = "No action required."

            else:
                status = "NOT_ASSESSED"
                title = "MFA status could not be determined"
                recommendation = "Verify MFA configuration and data availability."

            results.append({
                "check_id": self.check_id,
                "title": title,
                "severity": self.severity,
                "status": status,
                "resource": user["user"],
                "evidence": {
                    "user": user["user"],
                    "mfa_enabled": mfa_enabled
                },
                "recommendation": recommendation
            })

        return results