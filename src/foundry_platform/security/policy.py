from dataclasses import dataclass
from foundry_platform.core.models import Risk
@dataclass(frozen=True)
class Decision:allow:bool;approval:bool;reason:str
class Policy:
 deny={"credential.read","rbac.grant","policy.disable","network.unrestricted","production.delete"}
 def decide(self,a,roles=frozenset()):
  if a.tool in self.deny:return Decision(False,False,"prohibited capability")
  if a.risk==Risk.PRIVILEGED and "platform_admin" not in roles:return Decision(False,False,"privileged role required")
  approval=a.risk in {Risk.WRITE,Risk.EXTERNAL_WRITE,Risk.PRIVILEGED}
  return Decision(True,approval,"approval required" if approval else "allowed")
