from .base import Agent
from foundry_platform.core.models import Action,Risk
class MCPAgent(Agent):
 async def run(self,s):
  r=await self.g.call(Action(tool="toolbox.list",args={},risk=Risk.NETWORK));return {"last_result":r,"artifacts":s.get("artifacts",[])+([{"type":"toolbox","data":r.get("output")}] if r["ok"] else [])}
