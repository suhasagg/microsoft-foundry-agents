from foundry_platform.security.policy import Policy
from foundry_platform.core.models import Action,Risk
def test_privileged_denied():assert not Policy().decide(Action(tool="rbac.grant",risk=Risk.PRIVILEGED)).allow
def test_read_no_approval():assert not Policy().decide(Action(tool="search",risk=Risk.READ)).approval
def test_write_approval():assert Policy().decide(Action(tool="ticket.create",risk=Risk.WRITE)).approval
