from app.checks.guest_invitation_check import GuestInvitationCheck
def test_guest_invites_disabled():
    configuration={"m365":{"authorization_policy":{"allowInvitesFrom":"none"}}}
    assert GuestInvitationCheck().execute(configuration)[0]["status"]=="PASS"
def test_guest_invites_restricted():
    configuration={"m365":{"authorization_policy":{"allowInvitesFrom":"adminsAndGuestInviters"}}}
    assert GuestInvitationCheck().execute(configuration)[0]["status"]=="PASS"
def test_all_members_can_invite():
    configuration={"m365":{"authorization_policy":{"allowInvitesFrom":"adminsGuestInvitersAndAllMembers"}}}
    assert GuestInvitationCheck().execute(configuration)[0]["status"]=="REVIEW"
def test_everyone_can_invite():
    configuration={"m365":{"authorization_policy":{"allowInvitesFrom":"everyone"}}}
    assert GuestInvitationCheck().execute(configuration)[0]["status"]=="FAIL"
def test_guest_invitation_policy_unavailable():
    configuration={"m365":{}}
    assert GuestInvitationCheck().execute(configuration)[0]["status"]=="NOT_ASSESSED"
