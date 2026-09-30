from .base import Agent
from foundry_platform.core.models import Action,Risk
class ToolAgent(Agent):
 async def run(self,s):
  r=await self.g.call(Action(tool="foundry.model",args={"input":s["message"]},risk=Risk.NETWORK));return {"last_result":r,"artifacts":s.get("artifacts",[])+([{"type":"model_response","data":r.get("output")}] if r["ok"] else [])}
