from .base import Agent
class VerifierAgent(Agent):
 async def run(self,s):
  bad=[x for x in s.get("plan",{}).get("steps",[]) if x.get("status") not in ("done","failed")];v={"ok":not bad and not any(x.get("status")=="failed" for x in s.get("plan",{}).get("steps",[])),"unfinished":[x.get("id") for x in bad]};return {"verification":v,"last_result":v}
