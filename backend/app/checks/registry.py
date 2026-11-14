from app.checks.mfa_check import MFACheck
from app.checks.legacy_auth_check import LegacyAuthCheck
from app.checks.security_defaults_check import SecurityDefaultsCheck
from app.checks.guest_invitation_check import GuestInvitationCheck
class CheckRegistry:
    def __init__(self):
        self.checks={}
    def register(self,check_class):
        check_id=check_class.check_id
        if check_id in self.checks:
            raise ValueError(f"Check already registered: {check_id}")
        self.checks[check_id]=check_class
        return check_class
    def get_checks(self,platform=None):
        selected=[]

        for check_class in self.checks.values():
            if platform is None or check_class.platform==platform:
                selected.append(check_class())

        return selected
registry=CheckRegistry()
registry.register(MFACheck)
registry.register(LegacyAuthCheck)
registry.register(SecurityDefaultsCheck)
registry.register(GuestInvitationCheck)
