from .base import Agent
from foundry_platform.core.models import Action,Risk
class ResearchAgent(Agent):
 async def run(self,s):
  r=await self.g.call(Action(tool="foundry.search",args={"query":s["message"]},risk=Risk.NETWORK));return {"evidence":s.get("evidence",[])+([{"source":"search","content":str(r.get("output"))}] if r["ok"] else []),"last_result":r}
