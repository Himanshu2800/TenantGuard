from app.checks.base import BaseCheck
class GuestInvitationCheck(BaseCheck):
    check_id="M365-004"
    name="Guest Invitation Restrictions"
    description="Checks who is permitted to invite external guest users."
    severity="medium"
    platform="m365"
    def execute(self,configuration:dict)->list:
        configuration=self.get_platform_configuration(configuration)
        policy=configuration.get("authorization_policy")
        allow_invites=policy.get("allowInvitesFrom") if policy else None
        if policy is None or policy.get("available") is False or allow_invites is None:
            status="NOT_ASSESSED"
            title="Guest invitation policy could not be determined"
            recommendation="Verify the Microsoft Entra authorization policy."
        elif allow_invites=="none":
            status="PASS"
            title="Guest invitations are disabled"
            recommendation="No action required for this control."
        elif allow_invites=="adminsAndGuestInviters":
            status="PASS"
            title="Guest invitations are restricted to designated roles"
            recommendation="Periodically review users assigned guest inviter permissions."
        elif allow_invites=="adminsGuestInvitersAndAllMembers":
            status="REVIEW"
            title="All members can invite external guests"
            recommendation="Review whether all members need permission to invite external guests."
        elif allow_invites=="everyone":
            status="FAIL"
            title="Guest invitations are permitted for everyone"
            recommendation="Consider restricting guest invitations to administrators and designated guest inviters."
        else:
            status="NOT_ASSESSED"
            title="Guest invitation policy could not be determined"
            recommendation="Verify the Microsoft Entra authorization policy."

        return [{"check_id":self.check_id,"title":title,"severity":self.severity,"status":status,"resource":"Tenant-wide","evidence":{"allow_invites_from":allow_invites,"reason":policy.get("reason") if policy else None,"data_source":"Microsoft Graph authorizationPolicy"},"recommendation":recommendation}]
