from .base import Agent
from foundry_platform.security.guard import Guard
class SecurityAgent(Agent):
 async def run(self,s):
  x=Guard().inspect(s["message"]);return {"last_result":{"ok":not x["suspicious"],"security":x}}
